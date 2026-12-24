"""AI Office. Starts the local studio on this computer only: http://127.0.0.1:8791"""
import sys
from team import api,core,host
if __name__=='__main__':
    host.utf8();api.serve(int(sys.argv[1]) if len(sys.argv)>1 else core.PORT)
