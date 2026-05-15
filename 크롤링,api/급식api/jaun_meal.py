import urllib.request
import json
import datetime
import re

def get_meal_info(date):
    """
    NEIS API를 통해 특정 날짜의 자운고등학교 급식 정보를 가져옵니다.
    :param date: datetime.date 객체
    :return: 급식 메뉴 문자열 (급식이 없는 경우 None)
    """
    # 자운고등학교 코드
    ATPT_OFCDC_SC_CODE = "B10" # 서울특별시교육청
    SD_SCHUL_CODE = "7010703"  # 자운고등학교

    # 날짜 포맷팅 (YYYYMMDD)
    date_str = date.strftime("%Y%m%d")

    # API 요청 URL (Type=json)
    url = f"https://open.neis.go.kr/hub/mealServiceDietInfo?Type=json&ATPT_OFCDC_SC_CODE={ATPT_OFCDC_SC_CODE}&SD_SCHUL_CODE={SD_SCHUL_CODE}&MLSV_YMD={date_str}"

    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            res_data = response.read().decode('utf-8')
            data = json.loads(res_data)

            # 데이터 파싱
            if "mealServiceDietInfo" in data:
                meal_data_list = data["mealServiceDietInfo"][1]["row"]
                for meal_data in meal_data_list:
                    # 중식, 석식 등 구분 (보통 자운고는 중식을 제공)
                    meal_type = meal_data.get("MMEAL_SC_NM", "급식")
                    dish_nm = meal_data.get("DDISH_NM", "")
                    
                    # 알레르기 정보 및 특수문자(<br/> 등) 제거/정제
                    # 1. <br/> 을 줄바꿈으로 변경
                    dish_nm = dish_nm.replace("<br/>", "\n")
                    # 2. 알레르기 번호 (예: 1.2.3.) 제거 (정규식 사용)
                    dish_nm = re.sub(r'[0-9\.]+', '', dish_nm)
                    # 3. 괄호 제거 (보통 알레르기 번호가 괄호 안에 있거나 끝에 붙어있음)
                    dish_nm = re.sub(r'\(\)', '', dish_nm)
                    # 4. 불필요한 공백 제거
                    dish_nm = "\n".join([line.strip() for line in dish_nm.split("\n") if line.strip()])

                    return f"[{meal_type}]\n{dish_nm}"
            else:
                return None # 급식 정보 없음 (주말, 방학 등)

    except Exception as e:
        print(f"API 요청 중 에러 발생: {e}")
        return None

if __name__ == "__main__":
    print("="*30)
    print("자운고등학교 급식 정보 알리미")
    print("="*30)

    # 오늘 날짜
    today = datetime.date.today()
    
    # 오늘 포함하여 3일치 급식 정보 출력
    for i in range(3):
        target_date = today + datetime.timedelta(days=i)
        date_str_pretty = target_date.strftime("%Y년 %m월 %d일")
        
        print(f"\n▶ {date_str_pretty} 급식:")
        meal_info = get_meal_info(target_date)
        
        if meal_info:
            print(meal_info)
        else:
            print("급식 정보가 없습니다. (쉬는 날이거나 메뉴가 아직 등록되지 않았습니다.)")
