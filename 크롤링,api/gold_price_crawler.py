import urllib.request
import json
import csv
from datetime import datetime, timedelta

def fetch_gold_price(years=1):
    # 날짜 계산: 오늘부터 1년 전 (단순 계산 위해 365일 * years 로 계산)
    today = datetime.now()
    start_date = today - timedelta(days=365 * years)
    
    data_date_start = start_date.strftime("%Y.%m.%d")
    data_date_end = today.strftime("%Y.%m.%d")
    
    url = "https://koreagoldx.co.kr/api/price/chart/list"
    
    # 요청 페이로드 설정 (srchDt는 '1Y' 등으로 설정할 수 있으나, 
    # API에서 dataDateStart와 dataDateEnd를 우선적으로 참조합니다)
    payload = {
        "srchDt": f"{years}Y",
        "type": "Au",
        "dataDateStart": data_date_start,
        "dataDateEnd": data_date_end
    }
    
    data = json.dumps(payload).encode('utf-8')
    
    headers = {
        'Content-Type': 'application/json; charset=utf-8',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    req = urllib.request.Request(url, data=data, headers=headers)
    
    print(f"한국금거래소 {years}년치 시세 데이터 요청 중... ({data_date_start} ~ {data_date_end})")
    try:
        with urllib.request.urlopen(req) as response:
            response_data = response.read().decode('utf-8')
            json_data = json.loads(response_data)
            
            price_list = json_data.get("list", [])
            print(f"데이터 {len(price_list)}건 수신 완료.")
            return price_list
    except Exception as e:
        print(f"데이터 수집 중 오류 발생: {e}")
        return []

def save_to_csv(data, filename="gold_price_1year.csv"):
    if not data:
        print("저장할 데이터가 없습니다.")
        return
        
    # 저장할 컬럼 목록 (api 응답에서 제공하는 필드)
    # date: 날짜
    # s_pure: 살때 순금(24K), p_pure: 팔때 순금(24K)
    # p_18k: 팔때 18K, p_14k: 팔때 14K
    # s_silver: 살때 은, p_silver: 팔때 은
    # s_white: 살때 백금, p_white: 팔때 백금
    fieldnames = ['date', 's_pure', 'p_pure', 'p_18k', 'p_14k', 's_silver', 'p_silver', 's_white', 'p_white']
    
    with open(filename, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
        
        # 헤더명 한글화 (선택사항)
        writer.writerow({
            'date': '날짜',
            's_pure': '살때_순금(24K)',
            'p_pure': '팔때_순금(24K)',
            'p_18k': '팔때_18K',
            'p_14k': '팔때_14K',
            's_silver': '살때_은',
            'p_silver': '팔때_은',
            's_white': '살때_백금',
            'p_white': '팔때_백금'
        })
        
        for row in data:
            writer.writerow(row)
            
    print(f"데이터가 {filename} 파일로 성공적으로 저장되었습니다.")

if __name__ == "__main__":
    # 1. 1년치 금 시세 데이터 가져오기
    gold_data = fetch_gold_price(years=1)
    
    # 2. CSV 파일로 저장하기
    if gold_data:
        save_to_csv(gold_data)
