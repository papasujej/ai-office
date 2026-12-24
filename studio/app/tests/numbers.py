"""Numbers from YouTube Studio: only what the owner gave, one suggestion for each film, and an honest answer when there is too little."""
from tests.common import *
d=isolate('numbers')
from team import analytics as A,api
from team.core import *
def row(i,views=1000,engaged=700,watched=80,subs=5,**x):return dict(title=f'Film {i}',views=views,engaged=engaged,watched=watched,subscribers=subs,**x)
v=api.dispatch(dict(op='numbers',row=row(1,'1,000','700','80%')));ok('Typed numbers are read as typed',(v['rows'][0]['views'],v['rows'][0]['watched'])==(1000,80.0));ok('One film alone gets no advice',not v['rows'][0]['advice']['ready'],v['rows'][0]['advice']['text'])
for name,r,word in(('More engaged views than views',row(2,engaged=2000),'more engaged'),('Words instead of numbers',row(2,views='many'),'not a possible'),('Negative views',row(2,views=-4),'not a possible'),('Half a view',row(2,views='1.5'),'whole'),('A film without views',row(2,views=''),'needed'),('Another period',row(2,days=28),'first 7 days'),('No title',dict(row(2),title=' '),'title'),('Not a number',row(2,watched='nan'),'not a possible')):refused(f'{name} is refused',lambda:A.clean(r),Bad,word)
import datetime
refused('A film that is too new is refused',lambda:A.clean(row(2,posted=str(datetime.date.today()))),Bad,'full days')
for i in range(2,6):api.dispatch(dict(op='numbers',row=row(i)))
v=api.dispatch(dict(op='numbers',row=row(6,watched=48)));low=next(r for r in v['rows'] if r['title']=='Film 6')['advice'];ok('The weakest value is named, with a number to beat',low['ready'] and low['measure']=='watched' and low['value']==48 and low['beat']==80 and '80.0' in low['text'],low['text'])
v=api.dispatch(dict(op='numbers',row=row(7,views=120,engaged=60)));few=next(r for r in v['rows'] if r['title']=='Film 7')['advice'];ok('Few views are called too few',not few['ready'] and 'Too little' in few['text'],few['text'])
v=api.dispatch(dict(op='numbers',row=dict(title='Film 8',views=5000)));gap=next(r for r in v['rows'] if r['title']=='Film 8');ok('What was not given stays empty',gap['engaged'] is None and gap['stayed'] is None and not gap['advice']['ready'],gap['advice']['text'])
v=api.dispatch(dict(op='numbers',row=row(1,900,630)));ok('Typing a film again corrects it',sum(r['title']=='Film 1' for r in v['rows'])==1 and next(r for r in v['rows'] if r['title']=='Film 1')['views']==900)
T='Content,Video title,Video publish time,Views,Engaged views,Average percentage viewed (%),Subscribers\nTotal,,,3000,2000,70,9\nabc,"Bells, and more","Jan 5, 2025",2000,1500,71.5,6\ndef,Second one,"Jan 9, 2025",1000,500,66,3\n'
refused('A table needs the same period confirmed',lambda:api.dispatch(dict(op='import_numbers',text=T)),Bad,'first 7 days');n=len(A.rows());v=api.dispatch(dict(op='import_numbers',text=T,seven=True));got={r['title']:r for r in v['rows']};ok('A YouTube Studio table is imported without its totals',len(v['rows'])==n+2 and got['Bells, and more']['engaged']==1500 and got['Bells, and more']['posted']=='2025-01-05')
n=A.rows();refused('One wrong row imports nothing',lambda:api.dispatch(dict(op='import_numbers',text=T.replace('1000,500','1000,5000').replace('Second one','Third one'),seven=True)),Bad,'Nothing was imported');ok('The saved numbers are untouched',A.rows()==n)
refused('A table without views is refused',lambda:A.parse('Video title,Likes\na,3',True),Bad,'Views');v=api.dispatch(dict(op='drop_numbers',title='Film 7'));ok('A row can be removed',all(r['title']!='Film 7' for r in v['rows']))
(d/A.FILE).write_text('{"broken": 1}',encoding='utf-8');refused('A damaged file is reported and left alone',lambda:api.dispatch(dict(op='numbers',row=row(1))),Bad,'left as it is');ok('It was not overwritten',(d/A.FILE).read_text(encoding='utf-8')=='{"broken": 1}')
done(d)
