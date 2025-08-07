import mysql.connector
from mysql.connector import Error
from datetime import datetime
import logging

# === Setup Logging ===
log_file = "log.txt"
logging.basicConfig(filename=log_file, level=logging.INFO, format="%(asctime)s - %(message)s")

def fetch_batch_data():
    try:
        # Connect to MySQL
        conn = mysql.connector.connect(
            host="10.151.146.164",
            user="jgp",
            password="Dba22@Apb2024",
            database="jgp"
        )

        if conn.is_connected():
            cursor = conn.cursor()

            # 🟢 Query data from `batch`
            query = """
                SELECT 
                    CASE
                        WHEN a.batname LIKE 'apb_core%%' THEN 'core'
                        WHEN a.batname LIKE 'apb_aml%%' THEN 'aml'
                        WHEN a.batname LIKE 'apb_stp%%' THEN 'stp'
                        WHEN a.batname LIKE 'apb_report%%' THEN 'report'
                        ELSE 'unknown'
                    END AS module,
                    a.batnum,
                    DATE_FORMAT(a.batnum, '%%Y-%%m-%%d') AS batch_date,
                    DATE_FORMAT(a.batnum, '%%r') AS start_time,
                    DATE_FORMAT(a.endtime, '%%r') AS end_time,
                    TIME_FORMAT(TIMEDIFF(a.endtime, a.batnum), '%%H:%%i:%%s') AS usagetime,
                    CASE 
                        WHEN a.status = 'STOPPED' THEN 'SUCCESS'
                        ELSE a.status
                    END AS status,
                    NOW() AS backup_time
                FROM batch a
                WHERE a.batname NOT LIKE '%%ATP%%'
                  AND batnum LIKE DATE_FORMAT(NOW(), '%%Y%%m%%d%%')  -- only today's
                ORDER BY a.batnum
            """

            cursor.execute(query)
            results = cursor.fetchall()

            # 🟢 Insert into `batch_backup`
            insert_query = """
                INSERT INTO batch_backup 
                (module, batnum, batch_date, start_time, end_time, usagetime, status, backup_time)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """

            for row in results:
                cursor.execute(insert_query, row)

            conn.commit()
            logging.info("✅ Script ran successfully.")
            logging.info("📦 Data successfully backed up to MySQL.")

    except Error as e:
        logging.error("❌ Exception occurred:")
        logging.exception(e)

    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

# 🟢 Run the backup function
fetch_batch_data()
