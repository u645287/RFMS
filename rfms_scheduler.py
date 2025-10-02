import logging
import subprocess
import os
import sys
import io
os.chdir('D:\\github\\RFMS') 
sys.path.append(os.getcwd())
# 確保編碼
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
# 設定proxy -> 因為排程執行的環境與主環境不同，會吃不到環境變數
os.environ['HTTP_PROXY'] = 'http://proxy-n1.taipower.com.tw:3128'
os.environ['HTTPS_PROXY'] = 'http://proxy-n1.taipower.com.tw:3128'
# 設定日誌記錄
LOG_FILE = 'rfms_scheduler.log'
logging.basicConfig(filename=LOG_FILE, level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S',
                    encoding='utf-8')
logger = logging.getLogger(__name__)
def call_script(module_name, method, code_path):
    python_path = 'C:/Users/admin645109/anaconda3/python.exe'
    r_path = 'C:/Program Files/R/R-4.3.0/bin/x64/Rscript.exe'
    logger.info(f"[{module_name}] - start!")
    try:
        if method == 'python':
            process = subprocess.run([python_path, code_path],
                                     capture_output=True,
                                     text=True,
                                     encoding='utf-8',
                                     check=True,
                                     timeout=3600)
        elif method == 'r':
            script_directory = os.path.dirname(code_path)
            process = subprocess.run([r_path, code_path],
                                     cwd=script_directory,
                                     capture_output=True,
                                     text=True,
                                     encoding='utf-8',
                                     check=True,
                                     timeout=3600)
        # 成功完成的日誌記錄
        logger.info(f"[{module_name}] - 子進程成功完成。")
        if process.stdout:
            logger.info(f"[{module_name}] - 子進程 STDOUT:\n{process.stdout.strip()}")
        if process.stderr:
            logger.warning(f"[{module_name}] - 子進程 STDERR (警告或訊息):\n{process.stderr.strip()}")

    except subprocess.CalledProcessError as e:
        # 子進程返回非零碼，表示錯誤
        logger.error(f"[{module_name}] - 子進程執行失敗，返回碼：{e.returncode}")
        # **這裡進行修改**：在執行 strip() 前，先檢查 e.stdout 和 e.stderr 是否為 None
        if e.stdout:
            logger.error(f"[{module_name}] - 子進程 STDOUT:\n{e.stdout.strip()}")
        if e.stderr:
            logger.error(f"[{module_name}] - 子進程 STDERR:\n{e.stderr.strip()}")
        else:
            # 如果沒有 stderr 訊息，記錄一個預設的訊息
            logger.error(f"[{module_name}] - 子進程未回傳任何標準錯誤訊息。")
    except subprocess.TimeoutExpired:
        logger.error(f"[{module_name}] - 子進程執行超時。")
    except FileNotFoundError:
        logger.error(f"[{module_name}] - 找不到 Python 或 R 可執行檔。請檢查路徑：{python_path} 或 {r_path}", exc_info=True)
    except Exception as e:
        logger.error(f"[{module_name}] - 執行過程中發生未預期錯誤: {e}", exc_info=True)


# 工作宣告
def update_pv_tpri():
    '''
    光電預測 - 綜研所TPRI
    '''
    module_name = "update_pv_tpri"
    code_path = "pv_tpri.py"
    call_script(module_name, 'python', code_path)
    
def update_pv_kdso():
    '''
    光電預測 - 高雄調度處KDSO
    '''
    module_name = "update_pv_kdso"
    code_path = "pv_kdso.py"
    call_script(module_name, 'python', code_path)

def update_pv_weatherrisk():
    '''
    光電預測 - 天氣風險公司
    '''
    module_name = "update_pv_weatherrisk"
    code_path = "pv_weatherrisk.py"
    call_script(module_name, 'python', code_path)

def update_pv_thingnario():
    '''
    光電預測 - 慧景科技
    '''
    module_name = "update_pv_thingnario"
    code_path = "pv_thingnario.py"
    call_script(module_name, 'python', code_path)

def update_wind_weatherrisk():
    '''
    風電預測 - 天氣風險公司
    '''
    module_name = "update_wind_weatherrisk"
    code_path = "wind_weatherrisk.py"
    call_script(module_name, 'python', code_path)

def update_wind_tpri():
    '''
    風電預測 - 綜研所TPRI
    '''
    module_name = "update_wind_tpri"
    code_path = "wind_tpri.py"
    call_script(module_name, 'python', code_path)

#%% 排程宣告
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = BlockingScheduler()
#%% 排程時間設定
# 光電 #
scheduler.add_job(
    update_pv_tpri,
    CronTrigger.from_crontab('10 * * * *', timezone='Asia/Taipei'),
    id='1',
    name='光電預測更新 - TPRI',
    replace_existing=True      #如果存在就取代
)
scheduler.add_job(
    update_pv_kdso,
    CronTrigger.from_crontab('45 * * * *', timezone='Asia/Taipei'),
    id='2',
    name='光電預測更新 - KDSO',
    replace_existing=True      #如果存在就取代
)
scheduler.add_job(
    update_pv_weatherrisk,
    CronTrigger.from_crontab('0,5,10,15,20,25,30,35,40,45,50,55 * * * *', timezone='Asia/Taipei'),
    id='3',
    name='光電預測更新 - WEATHERRISK',
    replace_existing=True      #如果存在就取代
)
scheduler.add_job(
    update_pv_thingnario,
    CronTrigger.from_crontab('2,12,22,32,42,52 * * * *', timezone='Asia/Taipei'),
    id='4',
    name='光電預測更新 - THINGNARIO',
    replace_existing=True      #如果存在就取代
)
# 風力 #
scheduler.add_job(
    update_wind_weatherrisk,
    CronTrigger.from_crontab('3,13,23,33,43,53 * * * *', timezone='Asia/Taipei'),
    id='5',
    name='風電預測更新 - WEATHERRISK',
    replace_existing=True      #如果存在就取代
)
scheduler.add_job(
    update_wind_tpri,
    CronTrigger.from_crontab('11 * * * *', timezone='Asia/Taipei'),
    id='6',
    name='風電預測更新 - TPRI',
    replace_existing=True      #如果存在就取代
)
#%% 排程執行
scheduler.start()
 