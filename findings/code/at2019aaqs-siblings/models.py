import sncosmo as sn,os

names=['s11-'+s for s in '2004hx 2005lc 2005hl 2005hm 2005gi 2006fo 2006jo 2006jl'.split()]+['snana-'+s for s in '2004fe 2004gq 2004gv 2006ep 2007Y 2007nc 2006lc 2007ms 2006ix 2006ez'.split()]+['hsiao']
if __name__=='__main__':
 for n in names:
    try:print(n,sn.get_source(n).version,flush=True)
    except Exception as e:print(n,e,flush=True)
