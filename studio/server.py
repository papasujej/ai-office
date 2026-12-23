"""AI Office. Starts the local studio on this Mac only: http://127.0.0.1:8790"""
import sys
from team import api
if __name__=='__main__':api.serve(int(sys.argv[1]) if len(sys.argv)>1 else 8790)
