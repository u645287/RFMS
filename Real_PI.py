#!/usr/bin/python3
# %%
import requests
from dotenv import load_dotenv
import os
from datetime import datetime,timedelta
import pandas as pd
from Database import Database
# %%

# 讀取資料庫
db=Database()

# 撈取環境變數
load_dotenv()
url=os.getenv('PI_api_url')
user=os.getenv('PI_api_username')
password=os.getenv('PI_api_password')

# 設定抓取時間
now_TS=datetime.now()
End_TS=now_TS.replace(minute=(now_TS.minute//5)*5)
Start_TS=End_TS-timedelta(minutes=10)

# 創造api使用的參數時間格式
year=str(Start_TS.year)
month=str(Start_TS.month) if Start_TS.month>=10 else "0"+str(Start_TS.month)
day=str(Start_TS.day) if Start_TS.day>=10 else "0"+str(Start_TS.day)
hour=str(Start_TS.hour) if Start_TS.hour>=10 else "0"+str(Start_TS.hour)
minute=str(Start_TS.minute) if Start_TS.minute>=10 else "0"+str(Start_TS.minute)
Start_TS_format=year+month+day+hour+minute+"00"
year=str(End_TS.year)
month=str(End_TS.month) if End_TS.month>=10 else "0"+str(End_TS.month)
day=str(End_TS.day) if End_TS.day>=10 else "0"+str(End_TS.day)
hour=str(End_TS.hour) if End_TS.hour>=10 else "0"+str(End_TS.hour)
minute=str(End_TS.minute) if End_TS.minute>=10 else "0"+str(End_TS.minute)
End_TS_format=year+month+day+hour+minute+"00"

# 呼叫api
response=requests.post(url+Start_TS_format+"/"+End_TS_format+"/"+str(300),auth=(user,password))
response=response.json()["Items"]

# 整理所需資料
Dat=pd.DataFrame(columns=["TIMESTAMP","estimate","Type_ID"])
for i in range(len(response)):
   # print(str(i)+". "+response[i]['Fuel_Type'])
    if response[i]['Fuel_Type'] in ['Solar',"Wind"]:
        Type_ID=1 if response[i]['Fuel_Type']=="Solar" else 2
        for r in range(len(response[i]['Items'])):
            Dat.loc[Dat.shape[0],:]=[response[i]['Items'][r]['Timestamp'],response[i]['Items'][r]['Value'],Type_ID]
print(Dat)
sumDat=Dat.groupby(['TIMESTAMP','Type_ID']).sum().reset_index()
PV_Dat=sumDat.loc[sumDat["Type_ID"]==1,["TIMESTAMP","estimate"]]
Wind_Dat=sumDat.loc[sumDat["Type_ID"]==2,["TIMESTAMP","estimate"]]
print(PV_Dat)
print(Wind_Dat)
# 上傳至資料庫
db.Insert_real(PV_Dat, 1,6)
db.Insert_real(Wind_Dat, 2,6)
print("上傳資料庫成功!")
