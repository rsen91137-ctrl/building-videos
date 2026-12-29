import os
from clip3 import *
from pup import row,SK
os.chdir(S);w=W('jungle');R=[];K=[]
for x in range(557,564):
    for z in range(678,687):
        for y in(72,73,74):
            if w.g(x,y,z) in('short_grass','tall_grass','fern','large_fern','bush'):R.append(f'0 s {x} {y} {z} minecraft:air')
A,B=(564,73,681),(564,74,681);F=32
for i in range(F):
    t=i/30*20;s=((t+1)%6)/6
    if i<20 and i%2==0:R.append(f'{i} c {A[0]} {A[1]} {A[2]} {min(9,i//2)}')
    if i==20:R.append(f'{i} b {A[0]} {A[1]} {A[2]}')
    if i>=22 and i%2==0:R.append(f'{i} c {B[0]} {B[1]} {B[2]} {min(9,(i-22)//2)}')
    k=sm((i-19)/7);R.append(row(i,0,(562.62+.02*math.sin(t),72,681.55),-100,-98+2*math.sin(t*.4),14-20*k,swing=s,skin=5,item='minecraft:iron_axe')+' minecraft:torch')
    u=i/(F-1);p=mix((559.5,73.35,684.1),(560.6,73.15,684.5),u);y,pi=aim(p,mix((563.3,73.35,681.3),(563.4,73.5,681.3),u));K.append((i/30,*p,y,pi,60))
open(S+'shots/j5.pup','w').write('\n'.join(SK+R));open(S+'shots/j5.key','w').write('\n'.join(' '.join(f'{v:.4f}' for v in k) for k in K))
c='rd\t12\n'
for j,i in enumerate((6,18,28)):c+=f'pup\tj5\t{i}\nshot\tq_j5{j}\t'+'\t'.join(f'{v:.3f}' for v in K[i][1:6])+'\t60\t14\t7464\n'
open(S+'shots/cmd_VJ_5.txt','w').write(c+f'pup\tj5\npath\tj5\t30\t{F}\t40\t60\t7464\nquit\n')
