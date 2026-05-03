def validation_query(network):
    results = []
    
    for device in network['devices']:
        hostname = device['deviceInfo']['hostname']
        ip = device['ip']
        violation_found = False
        
        # Проверяем L2 интерфейсы
        for l2_interface in device.get('l2Interfaces', []):
            interface_name = l2_interface.get('name', '')
            state = l2_interface.get('state', {})
            
            admin_state = state.get('admin')
            oper_state = state.get('oper')
            
            # Проверяем, что admin и oper состояния совпадают
            # Исключаем случаи, когда оба состояния 'unspecified'
            if (admin_state != 'unspecified' and oper_state != 'unspecified' and 
                admin_state != oper_state):
                violation_found = True
        
                results.append({
                    "hostname": hostname,
                    "ip": ip,
                    "interface": interface_name,
                    "admin": admin_state,
                    "oper": oper_state,
                    "violation": violation_found,
                })
    
    return results