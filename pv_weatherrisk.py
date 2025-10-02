#!/usr/bin/python3
# %%
import numpy as np
import pandas as pd
from dotenv import load_dotenv
import os
from datetime import datetime,timedelta
from database import Database
import log

# %%
#############################
#### Step 0 : 讀取環境變數 ####
#############################
load_dotenv()
url = os.getenv("WRisk_api_url")
OutputPath = os.getenv('OutputPath')
# 取得系統時間
now_TS=datetime.strptime(str(datetime.now().replace(second=0))[:15]+"0:00", '%Y-%m-%d %H:%M:%S')

# %%
#########################
#### Step 1 : 呼叫API ####
#########################
try:
    Response=pd.read_csv(url+ (now_TS - timedelta(hours=0)).strftime('%Y%m%d%H%M.csv'))
except Exception as error:
    log.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 3,
                   error_type = 1, 
                   bonus = error)

# %%
##########################
#### Step 2 : 整理資料 ####
##########################
# 組裝為正確格式
try:
    WRisk=pd.DataFrame(np.ones((Response.shape[0],3)),
                       columns=["Forecast_TimeStamp","TimeStamp","estimate"])
    WRisk["Forecast_TimeStamp"]=str(now_TS)
    
    for i in range(Response.shape[0]):
        WRisk.loc[i,"TimeStamp"]=str(datetime.strptime(Response.loc[i,"PeriodEnd"], "%Y-%m-%d %H:%M:%S")+timedelta(hours=0))[:19]
        WRisk.loc[i,"estimate"]=Response.loc[i,"PvEstimate"]
        WRisk.loc[i,"estimate10"]=Response.loc[i,'PvEstimate10']
        WRisk.loc[i,"estimate90"]=Response.loc[i,'PvEstimate90']
except Exception as error:
    log.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 3,
                   error_type = 3, 
                   bonus = error)
    
# %%
##############################
#### Step 3 : 存到本地端csv並上傳 ####
##############################
try:
    # 上傳資料庫
    db=Database()
    db.Insert_Forecasting(Data = WRisk,Is_Org = 1,Type_ID = 1,Source_ID = 3)
except Exception as error:
    log.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 3,
                   error_type = 4, 
                   bonus = error)
print("success!")
