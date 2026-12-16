    import json
    data = request['data']
    if isinstance(data, basestring):
        data = json.loads(data)

    if 'paths' in data:
        # Read multiple tags
        paths = data['paths']
        results = []
        readings = system.tag.readBlocking(paths)
        for i, path in enumerate(paths):
            qv = readings[i]
            results.append({
                'path': path,
                'value': qv.value,
                'quality': str(qv.quality),
                'timestamp': str(qv.timestamp),
            })
        return {'json': results}

    elif 'tagPath' in data:
        # Write a single tag
        path = data['tagPath']
        value = data['value']
        data_type = data.get('dataType')
        if data_type:
            value = system.tag.DataType.valueOf(data_type).coerce(value)
        system.tag.writeBlocking([path], [value])
        return {'json': {'status': 'ok', 'tagPath': path, 'value': value}}

    else:
        return {'json': {'error': 'Invalid request body'}, 'response': {'code': 400}}
