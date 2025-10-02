# -*- coding: utf-8 -*-
"""
Created on Tue Jun 21 09:27:53 2022

@author: u645287
"""
from database import Database
import re
import os

def Insert_Log(TimeStamp,Type_ID,Forecast_Real,Source_Adj,Source_ID,error_type,bonus):
    # 連線資料庫
    db=Database()
    # Status
    Status=str(Type_ID)+Forecast_Real+Source_Adj+str(error_type)
    # Content
    Type="太陽光電" if Type_ID==1 else "風力發電"
    F_R="預測資料" if Forecast_Real=="F" else "實際資料"
    S_A="(原始)" if Source_Adj=="S" else "(調整)"
    if Forecast_Real=="F":
        Source=db.Get_Source()
        Source_Name=Source.loc[Source['SOURCE_ID']==Source_ID,"SOURCE_CNAME"].values[0]
    else:
        Source_Name="PI系統 API"    
    if error_type==1:
        Err_text="資料來源連線異常"
    elif error_type==2:
        Err_text="來源資料異常"
    elif error_type==3:
        Err_text="資料處理異常"
    elif error_type==4:
        Err_text="上傳資料異常"

    Content1="時間："+TimeStamp
    Content2="類型："+Type
    Content3="屬性："+F_R+S_A if Forecast_Real=="F" else "屬性："+F_R
    Content4="來源："+Source_Name
    Content5="錯誤資訊："+Err_text
    bonus = re.sub("\"|\'|\(|\)","",bonus)
    Content=Content1+'\n'+Content2+'\n'+Content3+'\n'+Content4+'\n'+Content5+'\n'+bonus
    db.Insert_Log(TimeStamp, Status, Content)
    os._exit(1)
