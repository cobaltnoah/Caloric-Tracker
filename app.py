from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)
diary_entries = {}
settings = {'daily_calorie_goal': 2000}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Fitness Tracker</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f5f7fa; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px 30px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .header h1 { font-size: 2em; margin-bottom: 5px; }
        .tabs { display: flex; background: white; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        .tab { flex: 1; padding: 18px; text-align: center; cursor: pointer; border: none; background: white; font-size: 16px; font-weight: 600; color: #666; border-bottom: 3px solid transparent; }
        .tab:hover { background: #f8f9fa; }
        .tab.active { color: #667eea; border-bottom-color: #667eea; }
        .tab-content { display: none; padding: 30px; }
        .tab-content.active { display: block; }
        .dashboard, .diary-container { max-width: 900px; margin: 0 auto; }
        .calorie-card, .meal-section, .exercise-section { background: white; border-radius: 15px; padding: 30px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); margin-bottom: 20px; }
        .calorie-equation { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 15px; margin-bottom: 30px; box-shadow: 0 4px 20px rgba(0,0,0,0.15); }
        .equation-row { display: flex; justify-content: space-around; align-items: center; font-size: 20px; font-weight: bold; margin-bottom: 15px; flex-wrap: wrap; gap: 10px; }
        .equation-item { text-align: center; }
        .equation-value { font-size: 36px; margin: 5px 0; }
        .equation-label { font-size: 14px; opacity: 0.9; }
        .equation-operator { font-size: 28px; opacity: 0.8; }
        .remaining-display { text-align: center; padding-top: 20px; border-top: 2px solid rgba(255,255,255,0.3); margin-top: 20px; }
        .remaining-value { font-size: 52px; font-weight: bold; margin-bottom: 5px; }
        .remaining-value.positive { color: #4ade80; }
        .remaining-value.negative { color: #f87171; }
        .meal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
        .meal-title { display: flex; align-items: center; gap: 10px; font-size: 22px; font-weight: bold; color: #333; }
        .meal-icon { font-size: 28px; }
        .meal-total { font-size: 20px; font-weight: bold; color: #667eea; }
        .food-item, .exercise-item { display: flex; justify-content: space-between; align-items: center; padding: 12px; background: #f8f9fa; border-radius: 8px; margin-bottom: 8px; }
        .food-name { font-weight: 600; color: #333; }
        .food-calories { color: #667eea; font-weight: bold; margin-right: 10px; }
        .delete-food { background: #dc3545; color: white; border: none; padding: 5px 12px; border-radius: 5px; cursor: pointer; font-size: 13px; }
        .delete-food:hover { background: #c82333; }
        .add-food-form { display: flex; gap: 10px; margin-top: 15px; }
        .add-food-form input { flex: 1; padding: 12px; border: 2px solid #e9ecef; border-radius: 8px; font-size: 14px; }
        .add-food-form input:focus { outline: none; border-color: #667eea; }
        .btn { padding: 15px 30px; border: none; border-radius: 10px; cursor: pointer; font-size: 16px; font-weight: 600; transition: all 0.3s; }
        .btn-primary { background: #667eea; color: white; width: 100%; }
        .btn-primary:hover { background: #5568d3; transform: translateY(-2px); }
        .btn-add { background: #28a745; color: white; padding: 12px 20px; }
        .btn-add:hover { background: #218838; }
        .calendar-nav { display: flex; justify-content: space-between; align-items: center; padding: 20px 0; margin-bottom: 20px; }
        .calendar-nav button { background: #667eea; color: white; border: none; padding: 12px 24px; border-radius: 10px; cursor: pointer; font-size: 16px; font-weight: 600; }
        .calendar-nav button:hover { background: #5568d3; }
        .calendar-nav h2 { color: #333; font-size: 1.8em; }
        .calendar-grid { background: white; border-radius: 15px; padding: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); display: grid; grid-template-columns: repeat(7, 1fr); gap: 10px; }
        .day-header { background: #495057; color: white; padding: 15px; text-align: center; font-weight: bold; border-radius: 8px; font-size: 14px; }
        .day-cell { background: white; border: 2px solid #e9ecef; min-height: 100px; padding: 10px; cursor: pointer; transition: all 0.2s; border-radius: 8px; }
        .day-cell:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
        .day-cell.today { border-color: #667eea; border-width: 3px; }
        .day-cell.under-limit { background: #d4edda; border-color: #28a745; }
        .day-cell.over-limit { background: #f8d7da; border-color: #dc3545; }
        .day-cell.empty { background: #f8f9fa; cursor: default; border: none; }
        .day-cell.empty:hover { transform: none; box-shadow: none; }
        .day-number { font-weight: bold; color: #333; margin-bottom: 8px; font-size: 16px; }
        .day-content { font-size: 12px; color: #666; font-weight: 600; }
        .modal { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); justify-content: center; align-items: center; z-index: 1000; }
        .modal.active { display: flex; }
        .modal-content { background: white; padding: 30px; border-radius: 15px; max-width: 500px; width: 90%; }
        .modal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
        .modal-header h3 { color: #333; font-size: 1.5em; }
        .close-btn { background: none; border: none; font-size: 28px; cursor: pointer; color: #666; }
        .form-group { margin-bottom: 20px; }
        .form-group label { display: block; margin-bottom: 8px; color: #495057; font-weight: 600; }
        .form-group input { width: 100%; padding: 12px; border: 2px solid #e9ecef; border-radius: 8px; font-size: 14px; }
        .form-group input:focus { outline: none; border-color: #667eea; }
        .home-summary { text-align: center; margin: 30px 0; }
        .net-calories { font-size: 72px; font-weight: bold; color: #667eea; margin-bottom: 10px; }
        .net-label { font-size: 20px; color: #666; margin-bottom: 20px; }
        .remaining-cals { font-size: 36px; font-weight: bold; margin-top: 20px; }
        .remaining-cals.positive { color: #28a745; }
        .remaining-cals.negative { color: #dc3545; }
    </style>
</head>
<body>
    <div class="header">
        <div class="container">
            <h1>🏋️ Fitness Tracker</h1>
            <p>Track your calories, meals, and fitness goals</p>
        </div>
    </div>

    <div class="tabs">
        <button class="tab active" onclick="switchTab('home', this)">🏠 Home</button>
        <button class="tab" onclick="switchTab('diary', this)">📔 Diary</button>
        <button class="tab" onclick="switchTab('calendar', this)">📅 Calendar</button>
    </div>

    <div class="container">
        <div id="home" class="tab-content active">
            <div class="dashboard">
                <div class="calorie-card">
                    <h2 id="todayDate" style="text-align:center; color:#666; margin-bottom:20px;"></h2>
                    <div class="home-summary">
                        <div class="net-calories" id="netCals">0</div>
                        <div class="net-label">Net Calories Today</div>
                        <div class="remaining-cals positive" id="remainingHome">2000 remaining</div>
                    </div>
                </div>
                <button class="btn btn-primary" onclick="goToDiary()" style="margin-bottom:15px;">Go to Diary to Add Meals →</button>
                <button class="btn btn-primary" onclick="openSettings()">⚙️ Daily Calorie Goal Settings</button>
            </div>
        </div>

        <div id="diary" class="tab-content">
            <div class="diary-container">
                <div class="calorie-equation">
                    <div class="equation-row">
                        <div class="equation-item">
                            <div class="equation-value" id="eqGoal">2000</div>
                            <div class="equation-label">Goal</div>
                        </div>
                        <div class="equation-operator">−</div>
                        <div class="equation-item">
                            <div class="equation-value" id="eqFood">0</div>
                            <div class="equation-label">Food</div>
                        </div>
                        <div class="equation-operator">+</div>
                        <div class="equation-item">
                            <div class="equation-value" id="eqEx">0</div>
                            <div class="equation-label">Exercise</div>
                        </div>
                        <div class="equation-operator">=</div>
                    </div>
                    <div class="remaining-display">
                        <div class="remaining-value positive" id="eqRem">2000</div>
                        <div class="equation-label">Remaining Calories</div>
                    </div>
                </div>

                <div class="meal-section">
                    <div class="meal-header">
                        <div class="meal-title"><span class="meal-icon">🌅</span><span>Breakfast</span></div>
                        <div class="meal-total" id="breakfastTotal">0 kcal</div>
                    </div>
                    <div id="breakfastList"></div>
                    <div class="add-food-form">
                        <input type="text" id="breakfastName" placeholder="Food name">
                        <input type="number" id="breakfastCal" placeholder="Calories">
                        <button class="btn btn-add" onclick="addFood('breakfast')">+ Add</button>
                    </div>
                </div>

                <div class="meal-section">
                    <div class="meal-header">
                        <div class="meal-title"><span class="meal-icon">☀️</span><span>Lunch</span></div>
                        <div class="meal-total" id="lunchTotal">0 kcal</div>
                    </div>
                    <div id="lunchList"></div>
                    <div class="add-food-form">
                        <input type="text" id="lunchName" placeholder="Food name">
                        <input type="number" id="lunchCal" placeholder="Calories">
                        <button class="btn btn-add" onclick="addFood('lunch')">+ Add</button>
                    </div>
                </div>

                <div class="meal-section">
                    <div class="meal-header">
                        <div class="meal-title"><span class="meal-icon">🌙</span><span>Dinner</span></div>
                        <div class="meal-total" id="dinnerTotal">0 kcal</div>
                    </div>
                    <div id="dinnerList"></div>
                    <div class="add-food-form">
                        <input type="text" id="dinnerName" placeholder="Food name">
                        <input type="number" id="dinnerCal" placeholder="Calories">
                        <button class="btn btn-add" onclick="addFood('dinner')">+ Add</button>
                    </div>
                </div>

                <div class="meal-section">
                    <div class="meal-header">
                        <div class="meal-title"><span class="meal-icon">🍿</span><span>Snacks</span></div>
                        <div class="meal-total" id="snacksTotal">0 kcal</div>
                    </div>
                    <div id="snacksList"></div>
                    <div class="add-food-form">
                        <input type="text" id="snacksName" placeholder="Food name">
                        <input type="number" id="snacksCal" placeholder="Calories">
                        <button class="btn btn-add" onclick="addFood('snacks')">+ Add</button>
                    </div>
                </div>

                <div class="exercise-section">
                    <div class="meal-header">
                        <div class="meal-title"><span class="meal-icon">💪</span><span>Exercise</span></div>
                        <div class="meal-total" style="color:#28a745;" id="exerciseTotal">0 kcal</div>
                    </div>
                    <div id="exerciseList"></div>
                    <div class="add-food-form">
                        <input type="text" id="exerciseName" placeholder="Exercise name">
                        <input type="number" id="exerciseCal" placeholder="Calories burned">
                        <button class="btn btn-add" onclick="addFood('exercise')">+ Add</button>
                    </div>
                </div>
            </div>
        </div>

        <div id="calendar" class="tab-content">
            <div class="calendar-nav">
                <button onclick="prevMonth()">← Previous</button>
                <h2 id="monthYear"></h2>
                <button onclick="nextMonth()">Next →</button>
            </div>
            <div class="calendar-grid" id="calendarGrid"></div>
        </div>
    </div>

    <div class="modal" id="settingsModal">
        <div class="modal-content">
            <div class="modal-header">
                <h3>Daily Calorie Goal</h3>
                <button class="close-btn" onclick="closeModal()">×</button>
            </div>
            <div class="form-group">
                <label>Daily Calorie Goal (kcal)</label>
                <input type="number" id="goalInput" placeholder="e.g., 2000">
            </div>
            <button class="btn btn-primary" onclick="saveSettings()">Save Goal</button>
        </div>
    </div>

    <script>
        let currentDate = new Date();
        let dailyGoal = 2000;
        const months = ['January','February','March','April','May','June','July','August','September','October','November','December'];
        const days = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];

        function formatDateKey(date) {
            return `${date.getFullYear()}-${date.getMonth()+1}-${date.getDate()}`;
        }

        function switchTab(tabName, el) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            if (el) el.classList.add('active');
            document.getElementById(tabName).classList.add('active');
            
            if (tabName === 'home') updateHome();
            else if (tabName === 'diary') loadDiary();
            else if (tabName === 'calendar') renderCalendar();
        }

        function goToDiary() {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            document.querySelectorAll('.tab')[1].classList.add('active');
            document.getElementById('diary').classList.add('active');
            loadDiary();
        }

        function updateHome() {
            const today = new Date();
            document.getElementById('todayDate').textContent = today.toLocaleDateString('en-US', {weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'});
            
            Promise.all([
                fetch('/get_settings').then(r => r.json()),
                fetch(`/get_diary?date=${formatDateKey(today)}`).then(r => r.json())
            ]).then(([settings, diary]) => {
                dailyGoal = settings.daily_calorie_goal;
                const food = (diary.breakfast || []).concat(diary.lunch || [], diary.dinner || [], diary.snacks || []).reduce((sum, item) => sum + item.calories, 0);
                const exercise = (diary.exercise || []).reduce((sum, item) => sum + item.calories, 0);
                const net = food - exercise;
                const remaining = dailyGoal - net;
                
                document.getElementById('netCals').textContent = net;
                document.getElementById('remainingHome').textContent = remaining >= 0 ? `${remaining} remaining` : `${Math.abs(remaining)} over`;
                document.getElementById('remainingHome').className = remaining >= 0 ? 'remaining-cals positive' : 'remaining-cals negative';
            });
        }

        function loadDiary() {
            const today = formatDateKey(new Date());
            Promise.all([
                fetch('/get_settings').then(r => r.json()),
                fetch(`/get_diary?date=${today}`).then(r => r.json())
            ]).then(([settings, diary]) => {
                dailyGoal = settings.daily_calorie_goal;
                renderMeal('breakfast', diary.breakfast || []);
                renderMeal('lunch', diary.lunch || []);
                renderMeal('dinner', diary.dinner || []);
                renderMeal('snacks', diary.snacks || []);
                renderExercise(diary.exercise || []);
                updateEquation();
            });
        }

        function renderMeal(mealName, items) {
            const total = items.reduce((sum, item) => sum + item.calories, 0);
            document.getElementById(`${mealName}Total`).textContent = `${total} kcal`;
            document.getElementById(`${mealName}List`).innerHTML = items.map((item, i) => 
                `<div class="food-item">
                    <span class="food-name">${item.name}</span>
                    <span>
                        <span class="food-calories">${item.calories} kcal</span>
                        <button class="delete-food" onclick="deleteFood('${mealName}', ${i})">×</button>
                    </span>
                </div>`
            ).join('');
        }

        function renderExercise(items) {
            const total = items.reduce((sum, item) => sum + item.calories, 0);
            document.getElementById('exerciseTotal').textContent = `${total} kcal`;
            document.getElementById('exerciseList').innerHTML = items.map((item, i) => 
                `<div class="exercise-item">
                    <span class="food-name">${item.name}</span>
                    <span>
                        <span class="food-calories" style="color:#28a745;">-${item.calories} kcal</span>
                        <button class="delete-food" onclick="deleteFood('exercise', ${i})">×</button>
                    </span>
                </div>`
            ).join('');
        }

        function updateEquation() {
            fetch(`/get_diary?date=${formatDateKey(new Date())}`).then(r => r.json()).then(diary => {
                const food = (diary.breakfast || []).concat(diary.lunch || [], diary.dinner || [], diary.snacks || []).reduce((sum, item) => sum + item.calories, 0);
                const exercise = (diary.exercise || []).reduce((sum, item) => sum + item.calories, 0);
                const remaining = dailyGoal - food + exercise;
                
                document.getElementById('eqGoal').textContent = dailyGoal;
                document.getElementById('eqFood').textContent = food;
                document.getElementById('eqEx').textContent = exercise;
                document.getElementById('eqRem').textContent = remaining;
                document.getElementById('eqRem').className = remaining >= 0 ? 'remaining-value positive' : 'remaining-value negative';
            });
        }

        function addFood(mealName) {
            const name = document.getElementById(`${mealName}Name`).value;
            const calories = parseInt(document.getElementById(`${mealName}Cal`).value);
            
            if (!name || !calories) {
                alert('Please enter both food name and calories');
                return;
            }
            
            fetch('/add_diary_item', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    date: formatDateKey(new Date()),
                    meal: mealName,
                    name: name,
                    calories: calories
                })
            }).then(() => {
                document.getElementById(`${mealName}Name`).value = '';
                document.getElementById(`${mealName}Cal`).value = '';
                loadDiary();
                updateHome();
            });
        }

        function deleteFood(mealName, index) {
            fetch('/delete_diary_item', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    date: formatDateKey(new Date()),
                    meal: mealName,
                    index: index
                })
            }).then(() => {
                loadDiary();
                updateHome();
            });
        }

        function openSettings() {
            fetch('/get_settings').then(r => r.json()).then(data => {
                document.getElementById('goalInput').value = data.daily_calorie_goal;
                document.getElementById('settingsModal').classList.add('active');
            });
        }

        function saveSettings() {
            const goal = parseInt(document.getElementById('goalInput').value);
            fetch('/save_settings', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({daily_calorie_goal: goal})
            }).then(() => {
                closeModal();
                updateHome();
                loadDiary();
            });
        }

        function closeModal() {
            document.getElementById('settingsModal').classList.remove('active');
        }

        function prevMonth() {
            currentDate.setMonth(currentDate.getMonth() - 1);
            renderCalendar();
        }

        function nextMonth() {
            currentDate.setMonth(currentDate.getMonth() + 1);
            renderCalendar();
        }

        function renderCalendar() {
            const year = currentDate.getFullYear();
            const month = currentDate.getMonth();
            document.getElementById('monthYear').textContent = `${months[month]} ${year}`;
            
            const firstDay = new Date(year, month, 1).getDay();
            const daysInMonth = new Date(year, month + 1, 0).getDate();
            
            Promise.all([
                fetch('/get_settings').then(r => r.json()),
                fetch('/get_all_diaries').then(r => r.json())
            ]).then(([settings, diaries]) => {
                let html = '';
                days.forEach(day => html += `<div class="day-header">${day}</div>`);
                
                for (let i = 0; i < firstDay; i++) {
                    html += '<div class="day-cell empty"></div>';
                }
                
                for (let day = 1; day <= daysInMonth; day++) {
                    const date = new Date(year, month, day);
                    const dateKey = formatDateKey(date);
                    const diary = diaries[dateKey] || {};
                    const isToday = new Date().toDateString() === date.toDateString();
                    
                    let food = 0, exercise = 0;
                    if (diary.breakfast) {
                        (diary.breakfast || []).concat(diary.lunch || [], diary.dinner || [], diary.snacks || [])
                            .forEach(item => food += item.calories);
                    }
                    if (diary.exercise) {
                        (diary.exercise || []).forEach(item => exercise += item.calories);
                    }
                    
                    const net = food - exercise;
                    let statusClass = '';
                    if (net > 0) {
                        statusClass = net <= settings.daily_calorie_goal ? 'under-limit' : 'over-limit';
                    }
                    
                    html += `
                        <div class="day-cell ${statusClass} ${isToday ? 'today' : ''}">
                            <div class="day-number">${day}</div>
                            ${net > 0 ? `<div class="day-content">${net} kcal</div>` : ''}
                        </div>
                    `;
                }
                
                document.getElementById('calendarGrid').innerHTML = html;
            });
        }

        updateHome();
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/get_settings')
def get_settings():
    return jsonify(settings)

@app.route('/save_settings', methods=['POST'])
def save_settings():
    data = request.json
    settings['daily_calorie_goal'] = data.get('daily_calorie_goal', 2000)
    return jsonify({'success': True})

@app.route('/get_diary')
def get_diary():
    date = request.args.get('date')
    default = {'breakfast': [], 'lunch': [], 'dinner': [], 'snacks': [], 'exercise': []}
    return jsonify(diary_entries.get(date, default))

@app.route('/add_diary_item', methods=['POST'])
def add_diary_item():
    data = request.json
    date = data['date']
    meal = data['meal']
    
    if date not in diary_entries:
        diary_entries[date] = {'breakfast': [], 'lunch': [], 'dinner': [], 'snacks': [], 'exercise': []}
    
    diary_entries[date][meal].append({
        'name': data['name'],
        'calories': data['calories']
    })
    return jsonify({'success': True})

@app.route('/delete_diary_item', methods=['POST'])
def delete_diary_item():
    data = request.json
    date = data['date']
    meal = data['meal']
    index = data['index']
    
    if date in diary_entries and meal in diary_entries[date]:
        diary_entries[date][meal].pop(index)
    
    return jsonify({'success': True})

@app.route('/get_all_diaries')
def get_all_diaries():
    return jsonify(diary_entries)

if __name__ == '__main__':
    print("Starting Fitness Tracker...")
    print("Open your browser to: http://localhost:5000")
    app.run(debug=True, port=5000)
