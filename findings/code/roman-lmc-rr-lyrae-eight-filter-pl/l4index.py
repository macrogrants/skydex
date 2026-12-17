import boto3, sys, re, pandas as pd
from botocore import UNSIGNED
from botocore.config import Config
s3 = boto3.client('s3', config=Config(signature_version=UNSIGNED), region_name='us-east-1')
rows=[]
for prog in sys.argv[2:]:
    n=0
    for page in s3.get_paginator('list_objects_v2').paginate(Bucket='stpubdata', Prefix=f'roman/public/{prog}/L4/'):
        for o in page.get('Contents',[]):
            rows.append(dict(prog=prog,key=o['Key'],size=o['Size'])); n+=1
    print(prog,n,flush=True)
df=pd.DataFrame(rows); df.to_parquet(sys.argv[1])
df['fn']=df.key.str.rsplit('/',n=1).str[1]
print(df.fn.str.replace(r'\d','#',regex=True).value_counts().head(20))
