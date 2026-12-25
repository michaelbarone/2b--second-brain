"""Central settings in _2b/config/: show, get, set, unset, validate and migrate.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/core/scripts/config.py show     <name> --vault <root>
  python -E -P _2b/framework/core/scripts/config.py get      <name> [path] --vault <root>
  python -E -P _2b/framework/core/scripts/config.py set      <name> <path> <value> --vault <root> [--dry-run]
  python -E -P _2b/framework/core/scripts/config.py unset    <name> <path> --vault <root> [--dry-run]
  python -E -P _2b/framework/core/scripts/config.py validate [name | all] --vault <root>
  python -E -P _2b/framework/core/scripts/config.py migrate  <name> --vault <root> [--dry-run]
  python -E -P _2b/framework/core/scripts/config.py check-schema <schema file>

<name> is a module slug (schema modules/<slug>/config.schema.json) or a shared file's name
(schema core/config/<name>.schema.json). The vault's file, _2b/config/<name>.json, holds only the values
the vault set, plus "config-version"; defaults come from the schema (set to the default value removes the
vault's own value instead of writing it). <path> is dotted: series.0.name.
<value> is read as JSON when it parses (8, true, ["a","b"], {"k": 1}) and as a plain string otherwise.
--framework <folder> reads schemas from another framework folder (tests and the build).

Output is JSON on stdout; messages go to stderr. Exit codes: 0 done, 1 error, 2 needs the user's input.
"""
import copy, json, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import store  # noqa: E402
from vault import VaultError, framework_dir, option, positional, root_from_args  # noqa: E402
from vault import check_options, error_text  # noqa: E402

KEYWORDS = {'type', 'properties', 'required', 'items', 'enum', 'default', 'description',
            'minimum', 'maximum', 'additionalProperties'}
ROOT_ONLY = {'title', 'config-version', 'migrations'}
TYPES = {'string', 'integer', 'number', 'boolean', 'object', 'array', 'null'}
VERSION_KEY = 'config-version'


# ---------- schema subset ----------

def type_ok(value, t):
    if t == 'string':
        return isinstance(value, str)
    if t == 'integer':
        return isinstance(value, int) and not isinstance(value, bool)
    if t == 'number':
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if t == 'boolean':
        return isinstance(value, bool)
    if t == 'object':
        return isinstance(value, dict)
    if t == 'array':
        return isinstance(value, list)
    if t == 'null':
        return value is None
    return False


def validate(value, schema, path='$'):
    """Errors (list of strings) for value against the schema subset."""
    errs = []
    if not isinstance(schema, dict):
        return errs
    t = schema.get('type')
    if t is not None:
        ts = t if isinstance(t, list) else [t]
        if not any(type_ok(value, x) for x in ts):
            return [f'{path}: expected {" or ".join(ts)}, got {json.dumps(value)}']
    if 'enum' in schema and value not in schema['enum']:
        errs.append(f'{path}: {json.dumps(value)} is not one of {json.dumps(schema["enum"])}')
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if 'minimum' in schema and value < schema['minimum']:
            errs.append(f'{path}: {value} is below the minimum {schema["minimum"]}')
        if 'maximum' in schema and value > schema['maximum']:
            errs.append(f'{path}: {value} is above the maximum {schema["maximum"]}')
    if isinstance(value, dict):
        props = schema.get('properties') or {}
        for k in schema.get('required') or []:
            if k not in value:
                errs.append(f'{path}: missing required setting "{k}"')
        extra = schema.get('additionalProperties', True)
        for k, v in value.items():
            if k in props:
                errs += validate(v, props[k], f'{path}.{k}')
            elif extra is False:
                errs.append(f'{path}: unknown setting "{k}"')
            elif isinstance(extra, dict):
                errs += validate(v, extra, f'{path}.{k}')
    if isinstance(value, list) and isinstance(schema.get('items'), dict):
        for i, v in enumerate(value):
            errs += validate(v, schema['items'], f'{path}.{i}')
    return errs


def check_schema(schema, path='$', root=True):
    """Errors for a schema that uses keywords outside the subset, or whose defaults don't validate."""
    errs = []
    if not isinstance(schema, dict):
        return [f'{path}: a schema must be a JSON object']
    for k in schema:
        if k not in KEYWORDS and not (root and k in ROOT_ONLY):
            errs.append(f'{path}: keyword "{k}" is outside the supported subset')
    t = schema.get('type')
    for x in (t if isinstance(t, list) else [t] if t else []):
        if x not in TYPES:
            errs.append(f'{path}: unknown type "{x}"')
    if root:
        if schema.get('type') != 'object':
            errs.append(f'{path}: a settings schema\'s root must be "type": "object"')
        cv = schema.get(VERSION_KEY, 1)
        if not (isinstance(cv, int) and not isinstance(cv, bool) and cv >= 1):
            errs.append(f'{path}: "{VERSION_KEY}" must be a whole number from 1')
        for i, m in enumerate(schema.get('migrations') or []):
            if not isinstance(m, dict) or not isinstance(m.get('to'), int):
                errs.append(f'{path}.migrations.{i}: needs "to" (a whole number)')
                continue
            for k in m:
                if k not in ('to', 'rename', 'remove'):
                    errs.append(f'{path}.migrations.{i}: unknown step "{k}" (use rename, remove)')
    for k, sub in (schema.get('properties') or {}).items():
        errs += check_schema(sub, f'{path}.{k}', False)
    if isinstance(schema.get('items'), dict):
        errs += check_schema(schema['items'], f'{path}.items', False)
    if isinstance(schema.get('additionalProperties'), dict):
        errs += check_schema(schema['additionalProperties'], f'{path}.additionalProperties', False)
    if 'default' in schema:
        errs += [f'default: {e}' for e in validate(schema['default'], {k: v for k, v in schema.items() if k != 'default'}, path)]
    return errs


def defaults(schema):
    """The value in effect when the vault set nothing."""
    if 'default' in schema:
        return copy.deepcopy(schema['default'])
    if schema.get('type') == 'object' or 'properties' in schema:
        out = {}
        for k, sub in (schema.get('properties') or {}).items():
            d = defaults(sub)
            if d is not None:
                out[k] = d
        return out
    return None


def merge(base, over):
    """Vault values over defaults: objects merge key by key; anything else (lists included) replaces."""
    if isinstance(base, dict) and isinstance(over, dict):
        out = dict(base)
        for k, v in over.items():
            out[k] = merge(base.get(k), v)
        return out
    return copy.deepcopy(over)


def sub_schema(schema, parts):
    s = schema
    for p in parts:
        if not isinstance(s, dict):
            return {}
        if p.isdigit() and isinstance(s.get('items'), dict):
            s = s['items']
        elif p in (s.get('properties') or {}):
            s = s['properties'][p]
        elif isinstance(s.get('additionalProperties'), dict):
            s = s['additionalProperties']
        else:
            return {}
    return s


# ---------- paths into values ----------

def split(path):
    parts = [p for p in (path or '').split('.') if p]
    if not parts:
        raise VaultError('a setting path is required (e.g. series.0.name)')
    if parts[0] == VERSION_KEY:
        raise VaultError(f'"{VERSION_KEY}" is changed only by migrate')
    return parts


def get_at(value, parts):
    for p in parts:
        if isinstance(value, dict) and p in value:
            value = value[p]
        elif isinstance(value, list) and p.isdigit() and int(p) < len(value):
            value = value[int(p)]
        else:
            return None
    return value


def set_at(value, parts, new, effective):
    """Set new at parts inside the overrides (value). A list on the way is copied from the value in effect,
    since lists replace rather than merge."""
    if not parts:
        return new
    head, rest = parts[0], parts[1:]
    eff_child = get_at(effective, [head]) if effective is not None else None
    if isinstance(value, list) or (value is None and isinstance(effective, list)):
        lst = list(value if isinstance(value, list) else copy.deepcopy(effective))
        if not head.isdigit():
            raise VaultError(f'"{head}" is not a list position')
        i = int(head)
        if i > len(lst):
            raise VaultError(f'position {i} is past the end of the list ({len(lst)} items)')
        cur = lst[i] if i < len(lst) else None
        item = set_at(copy.deepcopy(cur if cur is not None else eff_child), rest, new, eff_child)
        if i == len(lst):
            lst.append(item)
        else:
            lst[i] = item
        return lst
    obj = dict(value) if isinstance(value, dict) else {}
    child = obj.get(head)
    if isinstance(eff_child, list) and not isinstance(child, list) and rest:
        child = copy.deepcopy(eff_child)
    obj[head] = set_at(child, rest, new, eff_child)
    return obj


def unset_at(value, parts):
    if not isinstance(value, (dict, list)):
        return value, False
    head, rest = parts[0], parts[1:]
    if isinstance(value, list):
        if not head.isdigit() or int(head) >= len(value):
            return value, False
        lst = list(value)
        if rest:
            lst[int(head)], found = unset_at(lst[int(head)], rest)
            return lst, found
        del lst[int(head)]
        return lst, True
    if head not in value:
        return value, False
    obj = dict(value)
    if rest:
        obj[head], found = unset_at(obj[head], rest)
        if obj[head] == {}:
            del obj[head]
        return obj, found
    del obj[head]
    return obj, True


def parse_value(s):
    try:
        return json.loads(s)
    except ValueError:
        return s


# ---------- files ----------

def schema_path(fw, name):
    for p in (fw / 'modules' / name / 'config.schema.json', fw / 'core' / 'config' / f'{name}.schema.json'):
        if p.is_file():
            return p
    return None


def load_schema(fw, name):
    p = schema_path(fw, name)
    if not p:
        raise VaultError(f'no settings schema for "{name}" (modules/{name}/config.schema.json or core/config/{name}.schema.json)')
    return json.loads(store.read_text(p, None))


def config_file(root, name):
    if not name or '/' in name or '\\' in name or name.startswith('.'):
        raise VaultError(f'"{name}" is not a settings name')
    return Path(root) / '_2b' / 'config' / f'{name}.json'


def overrides_of(data):
    return {k: v for k, v in (data or {}).items() if k != VERSION_KEY}


def flatten(value, schema, vault, prefix=''):
    """One row per setting: objects open into their keys; lists and plain values are one row each."""
    rows = []
    props = schema.get('properties') or {}
    if isinstance(value, dict) and (props or schema.get('type') == 'object'):
        keys = list(props) + [k for k in value if k not in props]
        for k in keys:
            sub = props.get(k) or (schema.get('additionalProperties') if isinstance(schema.get('additionalProperties'), dict) else {})
            v = value.get(k)
            if v is None and k not in value:
                continue
            rows += flatten(v, sub, vault.get(k) if isinstance(vault, dict) else None, f'{prefix}{k}.')
        return rows
    rows.append({'path': prefix[:-1], 'value': value, 'set-by': 'vault' if vault is not None else 'default',
                 'description': schema.get('description', '')})
    return rows


# ---------- commands ----------

def cmd_show(root, fw, name):
    schema = load_schema(fw, name)
    f = config_file(root, name)
    data = store.read_json(f, None)
    over = overrides_of(data)
    eff = merge(defaults(schema), over)
    return {'name': name, 'file': str(f), 'file-exists': data is not None,
            'description': schema.get('description', ''), 'settings': flatten(eff, schema, over),
            'errors': validate(eff, schema)}


def cmd_get(root, fw, name, path):
    schema = load_schema(fw, name)
    eff = merge(defaults(schema), overrides_of(store.read_json(config_file(root, name), None)))
    return {'name': name, 'path': path or '', 'value': get_at(eff, split(path)) if path else eff}


def change(root, fw, name, path, fn, dry):
    schema = load_schema(fw, name)
    parts = split(path)
    f = config_file(root, name)
    result = {}

    def apply(data):
        data = data if isinstance(data, dict) else None
        over = overrides_of(data)
        dflt = defaults(schema)
        before_eff = merge(dflt, over)
        new_over = fn(copy.deepcopy(over), parts, before_eff)
        after_eff = merge(dflt, new_over)
        errs = validate(after_eff, schema)
        if errs:
            raise VaultError('the change isn\'t valid: ' + '; '.join(errs))
        result.update(name=name, path=path, file=str(f), before=get_at(before_eff, parts),
                      after=get_at(after_eff, parts), written=not dry and new_over != over)
        if new_over == over:
            result['note'] = 'nothing to write: the vault already has this value, or it is the default'
        out = {VERSION_KEY: (data or {}).get(VERSION_KEY, schema.get(VERSION_KEY, 1))}
        out.update(new_over)
        return out
    if dry:
        apply(store.read_json(f, None))
    else:
        store.update_json(f, apply)
    return result


def cmd_set(root, fw, name, path, raw, dry):
    value = parse_value(raw)
    dflt = defaults(load_schema(fw, name))

    def fn(over, parts, eff):
        # a value equal to the default isn't written: the vault's file holds only what differs
        if value is not None and not any(p.isdigit() for p in parts) and get_at(dflt, parts) == value:
            return unset_at(over, parts)[0]
        return set_at(over, parts, value, eff)
    return change(root, fw, name, path, fn, dry)


def cmd_unset(root, fw, name, path, dry):
    def fn(over, parts, eff):
        new, found = unset_at(over, parts)
        if not found:
            raise VaultError(f'"{path}" isn\'t set by the vault; it already has its default')
        return new
    return change(root, fw, name, path, fn, dry)


def cmd_validate(root, fw, which):
    folder = Path(root) / '_2b' / 'config'
    names = sorted(p.stem for p in folder.glob('*.json')) if folder.is_dir() else []
    if which and which != 'all':
        names = [which]
    files = []
    for name in names:
        f = config_file(root, name)
        row = {'name': name, 'file': str(f)}
        sp = schema_path(fw, name)
        try:
            data = store.read_json(f, None)
        except ValueError as e:
            files.append(dict(row, status='invalid', errors=[f'not valid JSON: {e}']))
            continue
        if data is None:
            files.append(dict(row, status='absent', errors=[]))
            continue
        if not sp:
            files.append(dict(row, status='unclaimed', errors=['no enabled module or core feature has a schema for it']))
            continue
        schema = json.loads(store.read_text(sp, None))
        errs = [] if isinstance(data, dict) else ['the file must hold a JSON object']
        if not errs:
            errs = validate(merge(defaults(schema), overrides_of(data)), schema)
        have, want = data.get(VERSION_KEY, 1) if isinstance(data, dict) else 0, schema.get(VERSION_KEY, 1)
        status = 'invalid' if errs else ('outdated' if have < want else 'ok')
        files.append(dict(row, status=status, errors=errs, **({'config-version': have, 'schema-version': want} if have < want else {})))
    return {'files': files, 'ok': all(r['status'] in ('ok', 'absent') for r in files)}


def cmd_migrate(root, fw, name, dry):
    schema = load_schema(fw, name)
    f = config_file(root, name)
    want = schema.get(VERSION_KEY, 1)
    result = {'name': name, 'file': str(f), 'steps': [], 'written': False}

    def apply(data):
        if not isinstance(data, dict):
            return data
        have = data.get(VERSION_KEY, 1)
        over = overrides_of(data)
        before = copy.deepcopy(over)
        for m in sorted(schema.get('migrations') or [], key=lambda m: m['to']):
            if not have < m['to'] <= want:
                continue
            for old, new in (m.get('rename') or {}).items():
                v = get_at(over, split(old))
                if v is not None:
                    over, _ = unset_at(over, split(old))
                    over = set_at(over, split(new), v, None)
                    result['steps'].append(f'{m["to"]}: renamed {old} to {new}')
            for gone in m.get('remove') or []:
                over, found = unset_at(over, split(gone))
                if found:
                    result['steps'].append(f'{m["to"]}: removed {gone}')
        errs = validate(merge(defaults(schema), over), schema)
        if errs:
            raise VaultError('after migrating, the settings aren\'t valid: ' + '; '.join(errs))
        result.update(before=before, after=over, **{'from': have, 'to': max(have, want)})
        out = {VERSION_KEY: max(have, want)}
        out.update(over)
        return out
    data = store.read_json(f, None)
    if data is None:
        result['note'] = 'the vault has no settings file for it; nothing to migrate'
        return result
    if data.get(VERSION_KEY, 1) >= want:
        result['note'] = f'already at config-version {data.get(VERSION_KEY, 1)}'
        return result
    if dry:
        apply(data)
    else:
        store.update_json(f, apply)
        result['written'] = True
    return result


def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False))
    sys.exit(code)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    cmds = {'show', 'get', 'set', 'unset', 'validate', 'migrate', 'check-schema'}
    if not argv or argv[0] not in cmds:
        sys.exit(__doc__)
    cmd, rest = argv[0], argv[1:]
    pos, dry = positional(rest), '--dry-run' in rest
    try:
        if cmd == 'check-schema':
            if len(pos) != 1:
                sys.exit(__doc__)
            errs = check_schema(json.loads(store.read_text(Path(pos[0]), None)))
            emit({'schema': pos[0], 'errors': errs}, 1 if errs else 0)
        root = root_from_args(rest)
        fw = framework_dir(root, option(rest, '--framework'))
        if cmd == 'show' and len(pos) == 1:
            out = cmd_show(root, fw, pos[0])
            emit(out, 1 if out['errors'] else 0)
        if cmd == 'get' and len(pos) in (1, 2):
            emit(cmd_get(root, fw, pos[0], pos[1] if len(pos) == 2 else None))
        if cmd == 'set' and len(pos) == 3:
            emit(cmd_set(root, fw, pos[0], pos[1], pos[2], dry))
        if cmd == 'unset' and len(pos) == 2:
            emit(cmd_unset(root, fw, pos[0], pos[1], dry))
        if cmd == 'validate' and len(pos) <= 1:
            out = cmd_validate(root, fw, pos[0] if pos else 'all')
            emit(out, 0 if out['ok'] else 1)
        if cmd == 'migrate' and len(pos) == 1:
            emit(cmd_migrate(root, fw, pos[0], dry))
        sys.exit(__doc__)
    except (VaultError, ValueError, store.LockTimeout, OSError) as e:
        print(f'error: {error_text(e)}', file=sys.stderr)
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
