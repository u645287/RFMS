#!/usr/bin/python3
# -*- coding: utf-8 -*-
# %%
from dotenv import load_dotenv
import os
import paramiko
from datetime import datetime,timedelta
import pandas as pd
import numpy as np
from Database import Database
import LOG
# %%
#############################
#### Step 0 : 讀取環境變數 ####
#############################
load_dotenv()
host = os.getenv("KDSO_host")
port = os.getenv("KDSO_port")
user = os.getenv("KDSO_user")
password = os.getenv("KDSO_password")
local_path = os.getenv("OutputPath")

# 取得系統預測時間
now_TS = datetime.now()
# 檔案時間
file_TS = now_TS.replace(minute=now_TS.minute//10*10) - timedelta(minutes=20)

# %%
#########################
#### Step 1 : 連上sftp ###
#########################
try:
    t=paramiko.Transport((host,22))
    t.connect(username=user,password=password)
    sftp=paramiko.SFTPClient.from_transport(t)
except:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 6,
                   error_type = 1, 
                   bonus = "連線到10.5.1.108發生錯誤!")

# %%
##########################
#### Step 2 : 取得資料 ####
##########################
try:
    ftp_path="/III_Repository/ensembleForecast/Solar/"
    file_name=file_TS.strftime('%Y%m%dT%H%M.csv')
    # 下載檔案
    sftp.get(ftp_path+"/"+file_name,local_path+"/KDSO/"+file_name)
except:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 6,
                   error_type = 2, 
                   bonus = "ftp"+host+"的"+ftp_path+"中並未包含檔案"+file_name)
# %%
##########################
#### Step 3 : 整理資料 ####
##########################
try:
    KDSO = pd.read_csv(local_path+"/KDSO/"+file_name)
except:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 6,
                   error_type = 3, 
                   bonus = "開啟檔案"+local_path+"/"+file_name+"時發生錯誤！")
try:
    TimeStamp = pd.Series(datetime.strptime(KDSO.loc[i,"date"][0:10] + " " + KDSO.loc[i,"date"][11:19],'%Y-%m-%d %H:%M:%S')  for i in range(KDSO.shape[0]))
    estimate = pd.Series(KDSO.loc[i,"summary"] for i in range(KDSO.shape[0]))
    KDSO_data = pd.DataFrame({"Forecast_TimeStamp" : str(now_TS)[:19],
                              "TimeStamp" : TimeStamp,
                              "estimate" : estimate})
except:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 6,
                   error_type = 3, 
                   bonus = "處理檔案"+local_path+"/"+file_name+"時發生錯誤！可能是格式有異動！")
# %%
#############################
#### Step 4 : 上傳到資料庫 ####
#############################
try:
    KDSO_data.to_csv(local_path+'/KDSO_'+file_name,index=False,encoding='big5')
    data = pd.read_csv(local_path+'/KDSO_'+file_name)
    db=Database()
    db.Insert_Forecasting(data, 1, 1, 6)
except Exception as error:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 2, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 4,
                   error_type = 4, 
                   bonus = 'include NA')
print("執行完畢!")
