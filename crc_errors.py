import textfsm
import io

# Допустимое количество CRC ошибок для интерфейса
errors_window = 70000

# TextFSM шаблоны для получения списка CRC ошибок на портах
templateDLinkDES = r'''Value Required Name (\S+)
Value CRC (\d+)

Start
  ^Port\s+: -> Continue.Record
  ^Port\s+:\s+${Name}
  ^\s+CRC Errors\s+:\s+${CRC}
'''
templateNAG = r'''Value Required Name (\S+)
Value CRC (\d+)

Start
  ^Interface -> Continue.Record
  ^\s+${Name}\sis\s\S+,\sline\sprotocol\sis\s\S+
  ^\s+\d+ input errors, ${CRC} CRC
'''

def validation_query(network):
    results = []
    
    for device in network['devices']:

        deviceIfCRC = []
        rawCommand = ""
            
        match device['versionDetail']['family']:
            case 'DES':
                fsm = textfsm.TextFSM(io.StringIO(templateDLinkDES))
                # Проверяем наличие commandOutputs
                if 'commandOutputs' in device:
                    for cmd in device['commandOutputs']:
                        if isinstance(cmd, dict) and cmd.get('command') == "show ports details":
                            rawCommand = cmd.get('rawOutput', "")
                            break
                if rawCommand:
                    try:
                        deviceIfCRC = fsm.ParseText(rawCommand)
                    except Exception as e:
                        print(f"Error parsing DES output: {e}")
                        deviceIfCRC = []
                    
            case 'SNR':
                fsm = textfsm.TextFSM(io.StringIO(templateNAG))
                # Проверяем наличие commandOutputs
                if 'commandOutputs' in device:
                    for cmd in device['commandOutputs']:
                        if isinstance(cmd, dict) and cmd.get('command') == "show interface detail":
                            rawCommand = cmd.get('rawOutput', "")
                            break
                if rawCommand:
                    try:
                        deviceIfCRC = fsm.ParseText(rawCommand)
                    except Exception as e:
                        print(f"Error parsing SNR output: {e}")
                        deviceIfCRC = []

        crcfIfs = []
        # Безопасно получаем l2Interfaces (по умолчанию пустой список)
        l2_interfaces = device.get('l2Interfaces', []) or []
        
        for l2If in l2_interfaces:
            # Проверяем, что l2If является словарем
            if not isinstance(l2If, dict):
                continue
                
            # Безопасно получаем switchport (по умолчанию пустой словарь)
            switchport = l2If.get('switchport', {}) or {}
            if switchport.get('stdMode') == "access":
                for crcIf in deviceIfCRC:
                    # Проверяем, что crcIf имеет как минимум 2 элемента
                    if len(crcIf) >= 2 and crcIf[0] == l2If.get('nameOriginal', "") and crcIf[1]:
                        try:
                            if int(crcIf[1]) > errors_window:
                                crcfIfs.append(f"{l2If.get('name', '')}@{crcIf[1]}")
                        except (ValueError, TypeError):
                            # Пропускаем некорректные значения CRC
                            continue
                            
        if crcfIfs:
            # Проверяем наличие необходимых ключей в device
            hostname = device.get('deviceInfo', {}).get('hostname', 'Unknown')
            ip = device.get('ip', 'Unknown')
            model = device.get('versionDetail', {}).get('model', "Unknown")
            results.append({
                "hostname": hostname,
                "ip": ip,
                "model": model,
                "interface@crc": crcfIfs,
                "violation": True
            })
            
    return results