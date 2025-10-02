#!/usr/bin/python3
# %%
import os
import numpy as np
import pandas as pd
import requests
from dotenv import load_dotenv
from datetime import datetime
from Database import Database
import LOG
# %%
#############################
#### Step 0 : 讀取環境變數 ####
#############################
load_dotenv()
url=os.getenv('thingnario_api_url_forecast')
api_key = os.getenv('thingnario_api_key')
OutputPath = os.getenv('OutputPath')
# 取得系統時間
now_TS=str(datetime.now().replace(second=0))[:15]+"0:00"

# %%
#########################
#### Step 1 : 呼叫API ####
#########################
try:
    headers = {'API-KEY': api_key,}
    Res=requests.get(url, auth=None, headers=headers)
    if Res.status_code==200:
        print("success request!")
        Response = Res.json()
    else:
        print("faul request!")
        LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 5,
                   error_type = 1, 
                   bonus = "Status_Code = " + str(Res.status_code))
except Exception as error:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 5,
                   error_type = 1, 
                   bonus = error)
    

# %%
##########################
#### Step 2 : 整理資料 ####
##########################
try:
    thingnario = pd.json_normalize(Response,'series')
    thingnario_PV=pd.DataFrame(np.zeros((thingnario.shape[0],5)),columns=["Forecast_TimeStamp","TimeStamp","estimate","estimate_upper","estimate_lower"])
    for t in range(thingnario.shape[0]):
        TS=datetime.strptime(thingnario.loc[t,"time"][:10]+" "+thingnario.loc[t,"time"][11:19],"%Y-%m-%d %H:%M:%S")
        thingnario_PV.loc[t,"TimeStamp"] = TS
        thingnario_PV.loc[t,"estimate"] = thingnario.loc[t,"kw_weather"]/1000
        thingnario_PV.loc[t,"estimate_upper"] = thingnario.loc[t,"kw_upper_bound"]/1000
        thingnario_PV.loc[t,"estimate_lower"] = thingnario.loc[t,"kw_lower_bound"]/1000
    now_TS=str(now_TS)[:19]
    thingnario_PV["Forecast_TimeStamp"] = now_TS
except Exception as error:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 5,
                   error_type = 3, 
                   bonus = error)

# %%
###################################
#### Step 3 : 存到本地端csv並上傳 ####
###################################
try:
    filename = datetime.now().strftime('thingnario_%Y%m%d%H%M.csv')
    # 上傳資料庫
    thingnario_PV.to_csv(OutputPath + '/' + filename,index=False,encoding='big5')
    data = pd.read_csv(OutputPath + '/' + filename)
    db=Database()
    db.Insert_Forecasting(data, 1, 1, 5)
    print("Insert to DB success!")

except Exception as error:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 5,
                   error_type = 4, 
                   bonus = error)

