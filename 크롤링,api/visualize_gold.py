import sys
import subprocess
import csv
from datetime import datetime

# 패키지 자동 설치 확인
def install_packages():
    try:
        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates
        import matplotlib.font_manager as fm
    except ImportError:
        print("필요한 패키지(matplotlib)를 설치합니다...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "matplotlib"])
        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates
        import matplotlib.font_manager as fm

install_packages()
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
# pyrefly: ignore [missing-import]
import matplotlib.font_manager as fm

# 한글 폰트 설정 (윈도우 맑은 고딕)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def read_data(filename):
    dates = []
    s_pure = []
    p_pure = []
    p_18k = []
    p_14k = []
    
    with open(filename, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                # '2026-05-15 11:37:09' 형식 파싱
                dt = datetime.strptime(row['날짜'], "%Y-%m-%d %H:%M:%S")
                dates.append(dt)
                s_pure.append(int(row['살때_순금(24K)']))
                p_pure.append(int(row['팔때_순금(24K)']))
                p_18k.append(int(row['팔때_18K']))
                p_14k.append(int(row['팔때_14K']))
            except (ValueError, KeyError) as e:
                pass
                
    # 날짜순 정렬
    sorted_data = sorted(zip(dates, s_pure, p_pure, p_18k, p_14k))
    return zip(*sorted_data)

def plot_24k_trend(dates, s_pure, p_pure):
    plt.figure(figsize=(12, 6))
    plt.plot(dates, s_pure, label='살 때 (24K)', color='#ff4757', linewidth=2)
    plt.plot(dates, p_pure, label='팔 때 (24K)', color='#2ed573', linewidth=2)
    
    plt.title('1년간 24K 순금 시세 추이', fontsize=16, fontweight='bold')
    plt.xlabel('날짜', fontsize=12)
    plt.ylabel('금액 (원)', fontsize=12)
    
    # y축 금액 포맷 (1,000,000)
    current_values = plt.gca().get_yticks()
    plt.gca().set_yticklabels(['{:,.0f}'.format(x) for x in current_values])
    
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(fontsize=12)
    plt.tight_layout()
    plt.savefig('gold_24k_trend.png', dpi=300)
    print("저장 완료: gold_24k_trend.png")
    plt.close()

def plot_sell_comparison(dates, p_pure, p_18k, p_14k):
    plt.figure(figsize=(12, 6))
    plt.plot(dates, p_pure, label='순금 24K', color='#ffa502', linewidth=2)
    plt.plot(dates, p_18k, label='18K', color='#3742fa', linewidth=2)
    plt.plot(dates, p_14k, label='14K', color='#ff7f50', linewidth=2)
    
    plt.title('1년간 금 팔 때 (24K, 18K, 14K) 시세 비교', fontsize=16, fontweight='bold')
    plt.xlabel('날짜', fontsize=12)
    plt.ylabel('금액 (원)', fontsize=12)
    
    current_values = plt.gca().get_yticks()
    plt.gca().set_yticklabels(['{:,.0f}'.format(x) for x in current_values])
    
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(fontsize=12)
    plt.tight_layout()
    plt.savefig('gold_sell_comparison.png', dpi=300)
    print("저장 완료: gold_sell_comparison.png")
    plt.close()

def plot_profit_margin(dates, s_pure, p_pure):
    plt.figure(figsize=(12, 6))
    
    # 살때와 팔때의 차이 (수수료 및 마진)
    diff = [s - p for s, p in zip(s_pure, p_pure)]
    
    plt.fill_between(dates, diff, color='#7bed9f', alpha=0.5)
    plt.plot(dates, diff, color='#2ed573', linewidth=2)
    
    plt.title('1년간 살 때와 팔 때의 가격 차이 (매매 기준율 스프레드)', fontsize=16, fontweight='bold')
    plt.xlabel('날짜', fontsize=12)
    plt.ylabel('가격 차이 (원)', fontsize=12)
    
    current_values = plt.gca().get_yticks()
    plt.gca().set_yticklabels(['{:,.0f}'.format(x) for x in current_values])
    
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig('gold_spread.png', dpi=300)
    print("저장 완료: gold_spread.png")
    plt.close()

if __name__ == "__main__":
    print("데이터를 읽어오는 중...")
    try:
        dates, s_pure, p_pure, p_18k, p_14k = read_data('gold_price_1year.csv')
        
        print("시각화 이미지를 생성합니다...")
        plot_24k_trend(dates, s_pure, p_pure)
        plot_sell_comparison(dates, p_pure, p_18k, p_14k)
        plot_profit_margin(dates, s_pure, p_pure)
        
        print("모든 이미지 생성이 완료되었습니다.")
    except FileNotFoundError:
        print("gold_price_1year.csv 파일을 찾을 수 없습니다. 크롤러를 먼저 실행해주세요.")
    except Exception as e:
        print(f"오류 발생: {e}")
