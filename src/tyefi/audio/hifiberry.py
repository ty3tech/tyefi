import time
from tyefi.__init__ import *
from tyefi.audio.__init__ import *
import subprocess
import threading


class HifiberryDsp(IDisposable):
    def __init__(self):
        self.__cmd_queue = []
        self.__active_proc: subprocess.Popen = None
        self.__active_thread: threading.Thread = None
        self.__abort = False
    
    def save(self):
        self.__run_cmd("save")
        
    def store(self):
        self.__run_cmd("store")
        
    def save_store(self):
        self.save()
        self.store()
        
    def set_limit(self, limit):
        self.__run_cmd("set-limit", limit)
                    
    def __on_cmd_finished(self):
        self.__active_proc = None
        self.__active_thread = None
                    
    def __run_cmd(self, *args):
        if self.__abort:
            return
        if self.__active_proc or self.__active_thread:
            self.__cmd_queue.append(["dsptoolkit", *args])
        else:
            def run_in_thread():
                while not self.__abort and len(self.__cmd_queue) > 0:
                    cmd = self.__cmd_queue.pop()
                    self.__active_proc = subprocess.Popen(cmd)
                    self.__active_proc.wait()
                self.__on_cmd_finished()
            
            self.__active_thread = threading.Thread(target=run_in_thread)
            self.__active_thread.start()

        
    def terminate_all(self, timeout=None):
        self.__abort = True
        
        if timeout == None:
            timeout = 10
            
        if self.__active_proc and self.__active_proc.poll() != None:
            self.__active_proc.terminate()
        if not self.wait_all(timeout / 2):
            if self.__active_proc and self.__active_proc.poll() != None:
                self.__active_proc.kill()
        return self.wait_all(timeout / 2)
        

    def wait_all(self, timeout=None):
        if timeout == None:
            timeout = 8
            
        start = time.time()
        while self.__active_proc or self.__active_thread or len(self.__cmd_queue) > 0:
            if timeout != None and time.time() - start > timeout:
                return False
            time.sleep(.01)
        return True
    
    def _on_dispose(self):
        if not self.wait_all():
            self.terminate_all()
            
        return super()._on_dispose()