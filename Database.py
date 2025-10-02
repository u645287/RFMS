#!/usr/bin/python3
# %%
import pandas as pd
from dotenv import load_dotenv
import os
import cx_Oracle
# %%

# 讀取環境設定檔
load_dotenv()
host = os.getenv('host')
port = os.getenv('port')
sid  = os.getenv('sid')
user = os.getenv('user')
password= os.getenv('password')
class Database(object):
    # 建構子
    def __init__(self, host=host, user=user, password=password, sslmode="disable"):
        oracle_tns = cx_Oracle.makedsn(host, 1521,service_name=sid)
        self.connection = cx_Oracle.connect(user, password, oracle_tns,encoding="UTF-8",nencoding="UTF-8")
        self.cursor = self.connection.cursor()
    # 解構子    
    def __del__(self):
         self.cursor.close()
         self.connection.close()  
         
    # 上傳預測資料到資料庫     
    def Insert_Forecasting(self,Data,Is_Org:int,Type_ID:int,Source_ID:int):
        Table="Renewable_Forecast_Original_Data" if Is_Org==1 else "Renewable_Forecast_Adjustment_Data"
        Item=Data.columns
        for r in range(Data.shape[0]):
            for i in range(2,Data.shape[1]): 
                try:
                    SQL="INSERT INTO "+Table+"(TYPE_ID,SOURCE_ID,FORECAST_TIMESTAMP,TIMESTAMP,ITEM,VALUE) Values("+str(Type_ID)+","+str(Source_ID)+",to_timestamp('"+Data.iloc[r,0]+"','yyyy-mm-dd hh24:mi:ss'),to_timestamp('"+Data.iloc[r,1]+"','yyyy-mm-dd hh24:mi:ss'),'"+Item[i]+"',"+str(Data.iloc[r,i])+") "
                    self.cursor.execute(SQL)
                except:
                    SQL="UPDATE "+Table+" SET VALUE="+str(Data.iloc[r,i])+" WHERE TYPE_ID="+str(Type_ID)+" and SOURCE_ID="+str(Source_ID)+" and FORECAST_TIMESTAMP=to_timestamp('"+str(Data.iloc[r,0])+"','yyyy-mm-dd hh24:mi:ss') and TIMESTAMP=to_timestamp('"+str(Data.iloc[r,1])+"','yyyy-mm-dd hh24:mi:ss') and ITEM='"+str(Item[i])+"' "
                    self.cursor.execute(SQL)
        self.connection.commit()

    # 上傳實際資料到資料庫
    def Insert_real(self,Data,Type_ID:int,Source_ID:int):
        for r in range(Data.shape[0]):
            try:
                SQL="INSERT INTO Renewable_Actual_Data VALUES("+str(Type_ID)+",to_timestamp('"+Data.iloc[r,0]+"','yyyy-mm-dd hh24:mi:ss'),"+str(Data.iloc[r,1])+","+str(Source_ID)+")"
                self.cursor.execute(SQL)
            except:
                SQL="UPDATE Renewable_Actual_Data SET VALUE="+str(Data.iloc[r,1])+" WHERE TYPE_ID="+str(Type_ID)+" and TimeStamp=to_timestamp('"+Data.iloc[r,0]+"','yyyy-mm-dd hh24:mi:ss') and SOURCE_ID =" + str(Source_ID)
                self.cursor.execute(SQL)        
        self.connection.commit()
        
    # 取得特定時間點之原始預測資料
    def Get_Origin_Data(self,Type_ID:int,Source_ID:int,Start_TS:str,End_TS:str):
        SQL1="SELECT * FROM RENEWABLE_FORECAST_ORIGINAL_DATA" 
        SQL2=" WHERE TYPE_ID="+str(Type_ID)
        SQL3="  AND  SOURCE_ID="+str(Source_ID)
        SQL4="  AND TIMESTAMP>=to_date('"+Start_TS+"','yyyy-mm-dd hh24:mi:ss')"
        SQL5="  AND TIMESTAMP<=to_date('"+End_TS+"','yyyy-mm-dd hh24:mi:ss') ORDER BY TIMESTAMP ASC"
        SQL=SQL1+SQL2+SQL3+SQL4+SQL5
        dat=pd.read_sql(SQL,self.connection)
        return dat
        
    # 取得特定時間點之實際發電資料
    def Get_Real_Data(self,Type_ID:int,Source_ID:int,Start_TS:str,End_TS:str):
        SQL1="SELECT TIMESTAMP,TYPE_ID,VALUE FROM RENEWABLE_ACTUAL_DATA"
        SQL2=" WHERE TYPE_ID="+str(Type_ID)+" AND SOURCE_ID="+str(Source_ID)
        SQL3="   AND TIMESTAMP>=to_date('"+Start_TS+"','yyyy-mm-dd hh24:mi:ss')"
        SQL4="   AND TIMESTAMP<=to_date('"+End_TS+"','yyyy-mm-dd hh24:mi:ss') ORDER BY TIMESTAMP ASC"
        SQL=SQL1+SQL2+SQL3+SQL4
        dat=pd.read_sql(SQL,self.connection)
        return dat
    
    def Insert_Log(self,TimeStamp,Status,Content):
        SQL1="INSERT INTO LOG "
        SQL2="Values (to_timestamp('"+TimeStamp+"','yyyy-mm-dd hh24:mi:ss'),'"+Status+"','"+Content+"')"
        SQL=SQL1+SQL2
        self.cursor.execute(SQL)
        self.connection.commit()
    
    def Get_Source(self):
        SQL="SELECT * FROM SOURCE"
        dat=pd.read_sql(SQL, self.connection)
        return dat
