    import json
    data = request['data']
    if isinstance(data, basestring):
        data = json.loads(data)
    action = data.get('action')

    def _plain(o):
        if o is None or isinstance(o, (bool, int, long, float, basestring)):
            return o
        if hasattr(o, 'items'):
            return dict((unicode(k), _plain(v)) for k, v in o.items())
        if hasattr(o, '__iter__'):
            return [_plain(x) for x in o]
        return unicode(o)

    if action == 'getConfig':
        tag_path = data['tagPath']
        tags = system.tag.getConfiguration(tag_path, False)
        if tags:
            return {'json': _plain(tags[0])}
        return {'json': {'error': 'Tag not found: ' + tag_path}, 'response': {'code': 404}}

    elif action == 'configure':
        tags_config = data['tags']
        edit_mode = data.get('editMode', 'm')
        provider = data.get('provider', 'default')
        base = provider if provider.startswith('[') else '[' + provider + ']'
        result = system.tag.configure(base, tags_config, edit_mode)
        return {'json': {'status': 'ok', 'results': [unicode(r) for r in result]}}

    elif action == 'deleteTags':
        tag_paths = data['tagPaths']
        system.tag.deleteTags(tag_paths)
        return {'json': {'status': 'deleted', 'count': len(tag_paths)}}

    elif action == 'listUDTTypes':
        provider = data.get('provider', 'default')
        # Browse the _types_ folder to list UDT definitions
        base = '[' + provider + ']_types_'
        cfg = system.tag.getConfiguration(base, True)
        types = []
        def _walk(node, prefix):
            for c in node.get('tags', []) or []:
                nm = unicode(c['name'])
                if unicode(c.get('tagType')) == 'UdtType':
                    types.append({'name': nm, 'path': base + '/' + prefix + nm})
                elif unicode(c.get('tagType')) == 'Folder':
                    _walk(c, prefix + nm + '/')
        if cfg:
            _walk(cfg[0], '')
        return {'json': types}

    elif action == 'getUDTDefinition':
        udt_path = data['udtPath']
        tags = system.tag.getConfiguration(udt_path, True)
        if tags:
            return {'json': _plain(tags[0])}
        return {'json': {'error': 'UDT not found: ' + udt_path}, 'response': {'code': 404}}

    else:
        return {'json': {'error': 'Unknown action: ' + str(action)}, 'response': {'code': 400}}
