#!/usr/bin/python3
# -*- coding: utf-8 -*-
# %%
from database import Database
from dotenv import load_dotenv
from ftplib import FTP
from datetime import datetime,timedelta
import os
import pandas as pd
import log
# %%
#############################
#### Step 0 : 讀取環境變數 ###
#############################
load_dotenv()
host = os.getenv("TPRI_host")
port = os.getenv("TPRI_port")
username = os.getenv("TPRI_user")
password = os.getenv("TPRI_password")
local_path = os.getenv("OutputPath")

# 取得系統時間
now_TS=datetime.now().replace(minute=0,second=0) - timedelta(hours = 1)

# %%
################################
#### Step 1 : 連接到綜研所FTP ###
################################
try:
    ftp = FTP(host,username,password)
except Exception as error:
    log.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 1, 
                   bonus = error)
    log.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 2, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 1, 
                   bonus = error)
    
# %%
#############################
#### Step 2 : 取得預測資料 ####
#############################
# 光電預測
try:
    ftp.cwd("/es")
    filename_pv = now_TS.strftime('%Y_%m_%dT%H%M_CapES.xlsx')
except:
    log.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 1, 
                   bonus = "無法切換到路徑/es (綜研所太陽光電預測所存放的路徑)")
# 取得並寫到本地端
try:
    local_filename = os.path.join(local_path, filename_pv)
    file = open(local_filename, 'wb')
    ftp.retrbinary('RETR '+ filename_pv, file.write)
    file.close()
except:
    log.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 1, 
                   bonus = "ftp"+host+"底下的/es內無"+filename_pv+"檔案!") 
ftp.close()
# %%
##########################
#### Step 3 : 資料處理 ####
##########################
# 讀取xlsx資料，並處理為所需格式
# 光電預測
try:
    TPRI_pv = pd.read_excel(local_path + "/" + filename_pv ,header = None,engine='openpyxl')
    TPRI_pv = TPRI_pv.iloc[:48]
    TPRI_pv.columns = ["TimeStamp","estimate"]
    TPRI_pv["Forecast_TimeStamp"] = str(now_TS)[:19]
    TPRI_pv = TPRI_pv[["Forecast_TimeStamp","TimeStamp","estimate"]]
except:
    log.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 3, 
                   bonus = "資料處理發生錯誤!")

# %%
#############################
#### Step 4 : 上傳到資料庫 ####
#############################
# 連線資料庫
try:
    db = Database()
except Exception as error:
    log.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 4, 
                   bonus = error)
# 光電
try:    
    db.Insert_Forecasting(Data = TPRI_pv,
                          Is_Org = 1,
                          Type_ID = 1,
                          Source_ID = 1)
except Exception as error:
    log.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 4, 
                   bonus = f'include NA:{error}')
# %%
print("success!")
