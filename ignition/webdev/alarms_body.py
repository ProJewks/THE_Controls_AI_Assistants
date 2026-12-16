    import json
    from java.util import Date
    from java.text import SimpleDateFormat

    def _parse_iso(iso_str):
        if iso_str is None:
            return None
        fmt = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ssX")
        return fmt.parse(iso_str)

    data = request['data']
    if isinstance(data, basestring):
        data = json.loads(data)
    action = data.get('action')

    if action == 'getActive':
        source_filter = data.get('sourceFilter', '')
        priority_filter = data.get('priorityFilter', '')
        state_filter = data.get('stateFilter', '')
        alarms = system.alarm.queryStatus(
            source=source_filter,
            priority=priority_filter,
            state=state_filter,
        )
        results = []
        for alarm in alarms:
            results.append({
                'eventId': str(alarm.eventId),
                'displayPath': str(alarm.displayPath),
                'source': str(alarm.source),
                'priority': str(alarm.priority),
                'state': str(alarm.state),
                'activeTime': str(alarm.activeTime),
                'ackTime': str(alarm.ackTime) if alarm.ackTime else None,
            })
        return {'json': results}

    elif action == 'getHistory':
        start_time = _parse_iso(data.get('startTime'))
        end_time = _parse_iso(data.get('endTime'))
        source_filter = data.get('sourceFilter', '')
        priority_filter = data.get('priorityFilter', '')
        max_results = data.get('maxResults', 100)
        results_ds = system.alarm.queryJournal(
            startDate=start_time,
            endDate=end_time,
            source=source_filter,
            priority=priority_filter,
        )
        entries = []
        for i in range(min(results_ds.rowCount, max_results)):
            row = {}
            for col in range(results_ds.columnCount):
                row[results_ds.getColumnName(col)] = str(results_ds.getValueAt(i, col))
            entries.append(row)
        return {'json': {'entries': entries, 'total': results_ds.rowCount}}

    elif action == 'acknowledge':
        event_ids = data['eventIds']
        ack_note = data.get('ackNote', '')
        from java.util import UUID
        uuid_list = [UUID.fromString(eid) for eid in event_ids]
        system.alarm.acknowledge(uuid_list, ack_note)
        return {'json': {'acknowledged': len(event_ids)}}

    else:
        return {'json': {'error': 'Unknown action: ' + str(action)}, 'response': {'code': 400}}
