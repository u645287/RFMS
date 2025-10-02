#!/usr/bin/python3
# -*- coding: utf-8 -*-
# %%
from Database import Database
from dotenv import load_dotenv
from ftplib import FTP
from datetime import datetime,timedelta
import os
import pandas as pd
import LOG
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
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 1, 
                   bonus = error)
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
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
# 風力預測
try:
    ftp.cwd("/wind_48hr/")
    filename_wind = now_TS.strftime('wind_%Y_%m_%dT%H%M_48hr.xlsx')
except:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 2, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 1, 
                   bonus = "無法切換到路徑/wind_48hr (綜研所預風力測所存放的路徑)")
# 取得並寫到本地端
try:
    local_filename = os.path.join(local_path, filename_wind)
    file = open(local_filename, 'wb')
    ftp.retrbinary('RETR '+ filename_wind, file.write)
    file.close()
except:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 2, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 1, 
                   bonus = "ftp" + host + "底下的/wind_48hr內無" + filename_wind + "檔案!")
ftp.close()

# %%
##########################
#### Step 3 : 資料處理 ####
##########################
# 讀取xlsx資料，並處理為所需格式
# 風力預測
try:
    TPRI_wind = pd.read_excel(local_path + "/" + filename_wind, header = None,engine='openpyxl')
    TPRI_wind = TPRI_wind.iloc[:48]
    TPRI_wind.columns = ["TimeStamp","estimate"]
    TPRI_wind["Forecast_TimeStamp"] = str(now_TS + timedelta(hours = 1))[:19]
    TPRI_wind = TPRI_wind[["Forecast_TimeStamp","TimeStamp","estimate"]]
except:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 2, 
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
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 4, 
                   bonus = error)
# 風電
try:    
    db.Insert_Forecasting(Data = TPRI_wind,
                          Is_Org = 1,
                          Type_ID = 2,
                          Source_ID = 1)
except Exception as error:
    LOG.Insert_Log(TimeStamp = str(now_TS)[:19],
                   Type_ID = 1, 
                   Forecast_Real = "F",
                   Source_Adj = "S", 
                   Source_ID = 1,
                   error_type = 4, 
                   bonus = error)
# %%
print("執行完成!")
