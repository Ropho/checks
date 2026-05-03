def validation_query(network):
    results = []

    # Обходим все устройства
    for device in network['devices']:

        # У всех устройств 1 STP entry
        # Если rootID == bridgeID значит устройство считает себя рутом
        if device['stp'].get('entries', []) == None:
            continue
        for stpEntry in device['stp']['entries']:
            if (stpEntry['vlanInfo']['rootID'] == stpEntry['vlanInfo']['bridgeID']
                and stpEntry['vlanInfo']['rootID'] != "" and stpEntry['vlanInfo']['rootID'] != "00-00-00-00-00-00"):

                # Ищем среди рутов устройства у которых мало соседей
                if device['neighbors'] is None:
                    results.append({
                        "hostname": device['deviceInfo']['hostname'],
                        "ip": device['ip'],
                        "violation": True,
                        "comment": "Устройство ошибочно выбрано STP root",
                        "root": stpEntry['vlanInfo']['rootID'],
                        "bridge": stpEntry['vlanInfo']['bridgeID']
                    })
                elif len(device['neighbors']) <= 2:
                    results.append({
                        "hostname": device['deviceInfo']['hostname'],
                        "ip": device['ip'],
                        "violation": True,
                        "comment": "Устройство ошибочно выбрано STP root",
                        "root": stpEntry['vlanInfo']['rootID'],
                        "bridge": stpEntry['vlanInfo']['bridgeID']
                    })
    
    return results