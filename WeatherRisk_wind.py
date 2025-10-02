#!/usr/bin/python3
# %%
import numpy as np
import pandas as pd
from dotenv import load_dotenv
import os
from datetime import datetime,timedelta
from Database import Database
import LOG

# %%
#############################
#### Step 0 : 讀取環境變數 ####
#############################
load_dotenv()
url0 = os.getenv("WRisk_wind_api_url")
OutputPath = os.getenv('OutputPath')

# %%
#########################
#### Step 1 : 呼叫API ####
#########################
try:
    file_TS=str((datetime.now()-timedelta(minutes=10)))[:15]+"0:00"
    TS=file_TS[:4]+file_TS[5:7]+file_TS[8:10]+file_TS[11:13]+file_TS[14:16]
    url = url0 + TS + ".csv"
    Response=pd.read_csv(url)
except Exception as error:
    LOG.Insert_Log(TimeStamp = str(file_TS)[:19],
                   Type_ID = 2, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 3,
                   error_type = 1, 
                   bonus = error)
    
# %%
##########################
#### Step 2 : 整理資料 ####
##########################
try:
    # 整理為所需格式
    WRisk_wind=pd.DataFrame(np.ones((Response.shape[0],3)),
                       columns=["Forecast_TimeStamp","TimeStamp","estimate"])
    WRisk_wind["Forecast_TimeStamp"]=file_TS
    
    for i in range(Response.shape[0]):
        WRisk_wind.loc[i,"TimeStamp"]=Response.loc[i,"time"]
        WRisk_wind.loc[i,"estimate"]=Response.loc[i,"output"]
        WRisk_wind.loc[i,"estimate5"]=Response.loc[i,"5%"]
        WRisk_wind.loc[i,"estimate95"]=Response.loc[i,"95%"]
except Exception as error:
    LOG.Insert_Log(TimeStamp = str(file_TS)[:19],
                   Type_ID = 2, 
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
    # 匯出為csv檔
    #filePath=OutputPath+"/WRisk_wind_"+file_TS[:4]+file_TS[5:7]+file_TS[8:10]+"_"+file_TS[11:13]+file_TS[14:16]+".csv"
    #WRisk_wind.to_csv(filePath,index=False)
    
    # 上傳資料庫
    db=Database()
    db.Insert_Forecasting(WRisk_wind, 1, 2, 3)
except Exception as error:
    LOG.Insert_Log(TimeStamp = str(file_TS)[:19],
                   Type_ID = 2, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 3,
                   error_type = 4, 
                   bonus = error)
print("執行完畢!")
# %%
