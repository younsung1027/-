document.addEventListener('DOMContentLoaded', () => {
    const ATPT_OFCDC_SC_CODE = "B10"; // 서울특별시교육청
    const SD_SCHUL_CODE = "7010703";  // 자운고등학교
    
    const container = document.getElementById('meal-cards-container');
    const datePicker = document.getElementById('start-date-picker');

    // 1. 날짜 선택기 기본값을 '오늘'로 설정
    const realToday = new Date();
    const yyyy = realToday.getFullYear();
    const mm = String(realToday.getMonth() + 1).padStart(2, '0');
    const dd = String(realToday.getDate()).padStart(2, '0');
    datePicker.value = `${yyyy}-${mm}-${dd}`;

    // 날짜 포맷팅 유틸 (YYYYMMDD API 요청용)
    function formatDateString(date) {
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        return `${year}${month}${day}`;
    }

    // 예쁜 날짜 문자열 생성 (예: 5월 15일)
    function getPrettyDate(date) {
        const month = date.getMonth() + 1;
        const day = date.getDate();
        return `${month}월 ${day}일`;
    }

    // 메뉴 정제 함수 (알레르기 번호, HTML 태그 등 제거)
    function cleanDishName(rawDish) {
        if (!rawDish) return "";
        let cleaned = rawDish.replace(/<br\s*\/?>/gi, '\n');
        cleaned = cleaned.replace(/[0-9.]+/g, '');
        cleaned = cleaned.replace(/\(\)/g, '');
        cleaned = cleaned.split('\n')
                         .map(line => line.trim())
                         .filter(line => line.length > 0)
                         .join('\n');
        return cleaned;
    }

    // 급식 정보 가져오기 (7일치)
    async function fetchMeals(startDateStr) {
        // 로딩 UI 표시
        container.innerHTML = `
            <div class="card loading-card">
                <div class="spinner"></div>
                <p>일주일치 급식 정보를 불러오는 중...</p>
            </div>
        `;

        const startDate = new Date(startDateStr);
        
        // 실제 오늘 날짜 (시/분/초 초기화하여 날짜만 비교)
        const today = new Date();
        today.setHours(0, 0, 0, 0);

        const mealPromises = [];
        const dateInfos = [];
        const weekStr = ['일', '월', '화', '수', '목', '금', '토'];

        // 선택한 날짜부터 7일치 데이터 요청 준비
        for (let i = 0; i < 7; i++) {
            const targetDate = new Date(startDate);
            targetDate.setDate(startDate.getDate() + i);
            targetDate.setHours(0, 0, 0, 0);
            
            const isToday = targetDate.getTime() === today.getTime();
            const dayOfWeekIndex = targetDate.getDay();
            
            // 라벨 설정 (오늘이면 '오늘', 아니면 '요일')
            let label = isToday ? "오늘" : `${weekStr[dayOfWeekIndex]}요일`;

            dateInfos.push({
                date: targetDate,
                label: label,
                isToday: isToday,
                dayOfWeek: dayOfWeekIndex
            });

            const dateStr = formatDateString(targetDate);
            const url = `https://open.neis.go.kr/hub/mealServiceDietInfo?Type=json&ATPT_OFCDC_SC_CODE=${ATPT_OFCDC_SC_CODE}&SD_SCHUL_CODE=${SD_SCHUL_CODE}&MLSV_YMD=${dateStr}`;
            
            mealPromises.push(fetch(url).then(res => res.json()).catch(err => null));
        }

        try {
            const results = await Promise.all(mealPromises);
            
            // 기존 로딩 표시 제거
            container.innerHTML = '';

            // 결과 렌더링
            results.forEach((data, index) => {
                const info = dateInfos[index];
                renderMealCard(info, data, index);
            });

        } catch (error) {
            container.innerHTML = `
                <div class="card" style="grid-column: 1 / -1; text-align: center;">
                    <p style="color: #e53e3e; font-weight: bold;">데이터를 불러오는 중 오류가 발생했습니다.</p>
                </div>
            `;
            console.error("API Fetch Error:", error);
        }
    }

    // 카드 렌더링 함수
    function renderMealCard(info, apiData, animationIndex) {
        const card = document.createElement('div');
        
        // 주말(토,일) 스타일링 클래스 추가
        let extraClasses = '';
        if (info.isToday) extraClasses += ' today';
        if (info.dayOfWeek === 0) extraClasses += ' weekend sunday'; // 일요일
        if (info.dayOfWeek === 6) extraClasses += ' weekend saturday'; // 토요일

        card.className = `card${extraClasses}`;
        card.style.animationDelay = `${animationIndex * 0.1}s`;

        let mealContentHtml = '';
        let mealTypeHtml = '';

        if (apiData && apiData.mealServiceDietInfo) {
            const rows = apiData.mealServiceDietInfo[1].row;
            if(rows && rows.length > 0) {
                const meal = rows[0];
                const type = meal.MMEAL_SC_NM || '급식';
                const cleanedMenu = cleanDishName(meal.DDISH_NM);
                
                mealTypeHtml = `<div class="meal-type">${type}</div>`;
                mealContentHtml = `<div class="meal-content">${cleanedMenu}</div>`;
            }
        } else {
            mealContentHtml = `<div class="no-meal">급식 정보가 없습니다.</div>`;
        }

        card.innerHTML = `
            <div class="card-header">
                <span class="day-label">${info.label}</span>
                <span class="date-badge">${getPrettyDate(info.date)}</span>
            </div>
            ${mealTypeHtml}
            ${mealContentHtml}
        `;

        container.appendChild(card);
    }

    // 날짜 선택기 변경 이벤트
    datePicker.addEventListener('change', (e) => {
        if (e.target.value) {
            fetchMeals(e.target.value);
        }
    });

    // 초기 실행 (선택된 날짜 기준)
    fetchMeals(datePicker.value);
});
