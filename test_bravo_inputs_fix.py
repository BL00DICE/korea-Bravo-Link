from bravo_inputs import InputState,PhysicalRules
s=InputState();r=PhysicalRules();m={'HDG':{'key':[0,1,0],'active':True,'mode':'Bascule'}}
s.feed([0,0]);state={'HDG':False};r.apply(state,m,s.snapshot(),0)
for t in (1,2):
 s.feed([0,1]);s.feed([0,0]);r.apply(state,m,s.snapshot(),t);assert state['HDG']==(t==1)
s.feed([0,0],1);s.feed([0,1],1);assert (256,1,0) in s.snapshot()[1]
print('Bascule rapide et séparation interfaces : OK')
