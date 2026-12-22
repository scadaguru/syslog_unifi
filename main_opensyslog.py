import os
import signal
import sys
import traceback

from opensyslog_helper import OpensyslogHelper
from opensyslog_syslog import OpensyslogSyslog
import restful_server

class OpensyslogMonitor:
    def __init__(self, config_folder):
        self.helper = OpensyslogHelper(config_folder)
        self.helper.print(self.helper.log_level_info, "OpensyslogMonitor: Starting Monitor")

        # ver-03: save in-memory notification history on 'docker stop' (SIGTERM) / Ctrl+C
        signal.signal(signal.SIGTERM, self.on_stop_signal)
        signal.signal(signal.SIGINT, self.on_stop_signal)

        restful_server.restful_server_start(self.helper)
        self.syslog = OpensyslogSyslog(self.helper)
        while True:
            try:
                self.helper.print(self.helper.log_level_debug, "OpensyslogMonitor: Start syslog monitor loop")
                self.syslog.monitor()
            except Exception as e:
                exception_info = "OpensyslogMonitor:exception: {}\n Call Stack: {}".format(str(e), str(traceback.format_exc()))
                self.helper.print(self.helper.log_level_error, exception_info)

    def on_stop_signal(self, signum, frame):
        self.helper.print(self.helper.log_level_info, f"OpensyslogMonitor: got signal {signum}, saving history and exiting")
        self.helper.flush_notification_history()
        os._exit(0)  # flask runs in a non-daemon thread, so sys.exit() would not stop the process

if __name__ == '__main__':
    if len(sys.argv) > 1:
        root_path = sys.argv[1]
        if not root_path.endswith("/"):
            root_path = root_path + "/"
    else:
        root_path = "/config/"
    print("Config folder: " + root_path)
    main_object = OpensyslogMonitor(root_path)
