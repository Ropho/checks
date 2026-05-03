def uptime_validation(network):
    results = []

    # Threshold: 1 day = 86400 seconds
    UPTIME_THRESHOLD_SECONDS = 86400

    for device in network['devices']:
        hostname = device['deviceInfo']['hostname']
        ip = device['ip']
        uptime = device['deviceInfo']['uptime']

        # Violation if uptime is below threshold
        violation = uptime < UPTIME_THRESHOLD_SECONDS

        results.append({
            "hostname": hostname,
            "ip": ip,
            "violation": violation,
        })

    return results