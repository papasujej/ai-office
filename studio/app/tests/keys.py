"""A key goes into the system's own safe place for passwords and comes back unchanged. The test uses an entry of its own and removes it. No real key is read."""
from tests.common import *
d=isolate('keys')
from team import cloud
from team.core import *
item=f'ai-office-test-{os.getpid()}';cloud.SERVICES['google']['item']=item
for n in(*cloud.SERVICES['google']['env'],cloud.SERVICES['google']['test']):os.environ.pop(n,None)
one,two='AIza'+'aB3_-'*7,'AQ.'+'xY9_-.'*8
try:
    ok('Without an entry there is no key',cloud.key('google',True)=='')
    cloud.save('google',f'  {one}\n');ok('A key is kept, without the blanks around it',cloud.key('google')==one)
    cloud.save('google',two);ok('A new key takes its place at once',cloud.key('google')==two)
    for bad in('','short','two words that are not a key at all','quote"quote"quote"quote"'):refused('Refused: '+(repr(bad)),lambda:cloud.save('google',bad),ValueError,'does not look like a key')
    ok('and the saved key stays',cloud.key('google',True)==two)
finally:
    if host.WIN:subprocess.run(['cmdkey',f'/delete:{item}'],capture_output=True)
    else:cloud._security('delete-generic-password','-s',item)
ok('The test entry is gone',cloud.key('google',True)=='')
done(d)
