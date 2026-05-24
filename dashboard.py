from flask import Flask, render_template_string
import oracledb
import os
import json
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

def get_connection():
    return oracledb.connect(
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        dsn=os.getenv("DB_DSN")
    )

def get_stats():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM EMPLOYEES WHERE STATUS = 'ACTIVE'")
    emp_count = cursor.fetchone()[0]
    cursor.execute("SELECT AVG(SALARY) FROM EMPLOYEES WHERE SALARY IS NOT NULL")
    avg_salary = round(float(cursor.fetchone()[0] or 0), 2)
    cursor.execute("SELECT SUM(BUDGET) FROM DEPARTMENTS")
    total_budget = float(cursor.fetchone()[0] or 0)
    cursor.execute("SELECT COUNT(*) FROM PROJECTS WHERE STATUS = 'ACTIVE'")
    active_projects = cursor.fetchone()[0]
    cursor.execute("SELECT AVG(RATING) FROM PERFORMANCE_REVIEWS")
    avg_rating = round(float(cursor.fetchone()[0] or 0), 1)
    cursor.execute("SELECT COUNT(*) FROM DEPARTMENTS")
    dept_count = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return {
        "emp_count": emp_count,
        "avg_salary": avg_salary,
        "total_budget": total_budget,
        "active_projects": active_projects,
        "avg_rating": avg_rating,
        "dept_count": dept_count
    }

def get_dept_data():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT D.DEPT_NAME, COUNT(E.EMPLOYEE_ID) AS EMP_COUNT,
               NVL(AVG(E.SALARY), 0) AS AVG_SALARY, D.BUDGET
        FROM DEPARTMENTS D
        LEFT JOIN EMPLOYEES E ON D.DEPT_ID = E.DEPT_ID
        GROUP BY D.DEPT_NAME, D.BUDGET
        ORDER BY D.BUDGET DESC
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [{"dept": r[0], "emp_count": r[1],
             "avg_salary": round(float(r[2]), 0),
             "budget": float(r[3])} for r in rows]

def get_employees():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT E.FIRST_NAME, E.LAST_NAME, J.JOB_TITLE,
               D.DEPT_NAME, E.SALARY, E.STATUS,
               NVL(PR.RATING, 0) AS RATING
        FROM EMPLOYEES E
        JOIN JOBS J ON E.JOB_ID = J.JOB_ID
        JOIN DEPARTMENTS D ON E.DEPT_ID = D.DEPT_ID
        LEFT JOIN PERFORMANCE_REVIEWS PR ON E.EMPLOYEE_ID = PR.EMPLOYEE_ID
        ORDER BY E.SALARY DESC NULLS LAST
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [{"name": f"{r[0]} {r[1]}", "job": r[2], "dept": r[3],
             "salary": float(r[4]) if r[4] else 0,
             "status": r[5], "rating": float(r[6])} for r in rows]

def get_top_performers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT E.FIRST_NAME || ' ' || E.LAST_NAME,
               J.JOB_TITLE, PR.RATING, PR.COMMENTS
        FROM PERFORMANCE_REVIEWS PR
        JOIN EMPLOYEES E ON PR.EMPLOYEE_ID = E.EMPLOYEE_ID
        JOIN JOBS J ON E.JOB_ID = J.JOB_ID
        ORDER BY PR.RATING DESC
        FETCH FIRST 5 ROWS ONLY
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [{"name": r[0], "job": r[1],
             "rating": float(r[2]), "comments": r[3]} for r in rows]

def get_salary_changes():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT E.FIRST_NAME || ' ' || E.LAST_NAME,
               SH.OLD_SALARY, SH.NEW_SALARY,
               SH.CHANGE_REASON, SH.CHANGE_DATE
        FROM SALARY_HISTORY SH
        JOIN EMPLOYEES E ON SH.EMPLOYEE_ID = E.EMPLOYEE_ID
        ORDER BY SH.CHANGE_DATE DESC
        FETCH FIRST 10 ROWS ONLY
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [{"name": r[0], "old_salary": float(r[1]),
             "new_salary": float(r[2]), "reason": r[3],
             "date": str(r[4])[:10]} for r in rows]

def get_projects():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT P.PROJECT_NAME, P.STATUS, P.BUDGET,
               P.START_DATE, P.END_DATE, D.DEPT_NAME
        FROM PROJECTS P
        JOIN DEPARTMENTS D ON P.DEPT_ID = D.DEPT_ID
        ORDER BY P.BUDGET DESC
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [{"name": r[0], "status": r[1], "budget": float(r[2]),
             "start": str(r[3])[:10], "end": str(r[4])[:10],
             "dept": r[5]} for r in rows]

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Oracle 23ai Admin Dashboard</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@2.44.0/tabler-icons.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<style>
  :root {
    --bg: #0b0c1a;
    --surface: #12142a;
    --surface2: #1a1d3a;
    --border: rgba(255,255,255,0.07);
    --accent: #6c63ff;
    --accent2: #00d4aa;
    --accent3: #ff6b6b;
    --text: #e8eaf6;
    --muted: #7986cb;
    --card-h: 160px;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: var(--bg); color: var(--text); font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; min-height: 100vh; }

  /* Header */
  .header {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 18px 32px;
    display: flex; justify-content: space-between; align-items: center;
    position: sticky; top: 0; z-index: 100;
    backdrop-filter: blur(10px);
  }
  .header-left h1 { font-size: 20px; font-weight: 600; color: var(--text); letter-spacing: -0.3px; }
  .header-left p { font-size: 12px; color: var(--muted); margin-top: 2px; }
  .header-right { display: flex; gap: 10px; align-items: center; }
  .badge-live { background: rgba(0,212,170,0.15); color: var(--accent2); border: 1px solid rgba(0,212,170,0.3); padding: 4px 10px; border-radius: 20px; font-size: 11px; font-weight: 600; display: flex; align-items: center; gap: 5px; }
  .badge-live::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: var(--accent2); animation: pulse 2s infinite; }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.4} }
  .btn-link { background: var(--surface2); border: 1px solid var(--border); color: var(--muted); padding: 6px 14px; border-radius: 8px; font-size: 12px; text-decoration: none; display: flex; align-items: center; gap: 5px; transition: all 0.2s; }
  .btn-link:hover { border-color: var(--accent); color: var(--accent); }

  /* Layout */
  .container { padding: 24px 32px; max-width: 1440px; margin: 0 auto; }

  /* Section title */
  .section-title { font-size: 11px; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 12px; }

  /* Stat cards */
  .stats-grid { display: grid; grid-template-columns: repeat(6, 1fr); gap: 14px; margin-bottom: 28px; }
  .stat-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 20px;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s, border-color 0.2s;
  }
  .stat-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 3px;
    border-radius: 14px 14px 0 0;
  }
  .stat-card:nth-child(1)::before { background: linear-gradient(90deg, #6c63ff, #a855f7); }
  .stat-card:nth-child(2)::before { background: linear-gradient(90deg, #00d4aa, #059669); }
  .stat-card:nth-child(3)::before { background: linear-gradient(90deg, #f59e0b, #ef4444); }
  .stat-card:nth-child(4)::before { background: linear-gradient(90deg, #3b82f6, #6c63ff); }
  .stat-card:nth-child(5)::before { background: linear-gradient(90deg, #ec4899, #f43f5e); }
  .stat-card:nth-child(6)::before { background: linear-gradient(90deg, #10b981, #00d4aa); }
  .stat-card:hover { transform: translateY(-3px); border-color: rgba(108,99,255,0.4); }
  .stat-icon { font-size: 22px; color: var(--muted); margin-bottom: 12px; }
  .stat-value { font-size: 26px; font-weight: 700; color: var(--text); line-height: 1; }
  .stat-label { font-size: 11px; color: var(--muted); margin-top: 6px; text-transform: uppercase; letter-spacing: 0.8px; }

  /* Charts grid */
  .charts-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 28px; }
  .chart-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 22px;
  }
  .chart-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px; }
  .chart-title { font-size: 13px; font-weight: 600; color: var(--text); }
  .chart-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }

  /* Table cards */
  .table-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 22px;
    margin-bottom: 14px;
    overflow-x: auto;
  }
  .table-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
  .table-title { font-size: 13px; font-weight: 600; color: var(--text); }
  .count-badge { background: var(--surface2); border: 1px solid var(--border); color: var(--muted); padding: 2px 8px; border-radius: 20px; font-size: 11px; }
  table { width: 100%; border-collapse: collapse; }
  th { text-align: left; padding: 8px 12px; color: var(--muted); font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 1px; border-bottom: 1px solid var(--border); }
  td { padding: 10px 12px; font-size: 13px; border-bottom: 1px solid rgba(255,255,255,0.03); vertical-align: middle; }
  tr:last-child td { border-bottom: none; }
  tbody tr:hover td { background: rgba(255,255,255,0.02); }
  .name-cell { font-weight: 500; color: var(--text); }
  .muted-cell { color: var(--muted); }

  /* Badges */
  .badge { padding: 3px 9px; border-radius: 20px; font-size: 11px; font-weight: 600; }
  .badge-active { background: rgba(0,212,170,0.12); color: #00d4aa; border: 1px solid rgba(0,212,170,0.25); }
  .badge-completed { background: rgba(108,99,255,0.12); color: #a5b4fc; border: 1px solid rgba(108,99,255,0.25); }

  /* Rating bar */
  .rating-wrap { display: flex; align-items: center; gap: 8px; }
  .rating-bar { flex: 1; max-width: 70px; height: 4px; background: var(--surface2); border-radius: 4px; overflow: hidden; }
  .rating-fill { height: 100%; border-radius: 4px; background: linear-gradient(90deg, #6c63ff, #00d4aa); }
  .rating-num { font-size: 12px; color: var(--muted); min-width: 24px; }

  /* Salary change */
  .salary-up { color: #00d4aa; font-weight: 600; }
  .salary-down { color: #ff6b6b; font-weight: 600; }
  .salary-old { color: var(--muted); text-decoration: line-through; }

  /* Bottom grid */
  .bottom-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 14px; }

  /* Dept mini chart */
  .dept-bar-row { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
  .dept-bar-label { font-size: 12px; color: var(--muted); width: 130px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .dept-bar-track { flex: 1; height: 6px; background: var(--surface2); border-radius: 4px; overflow: hidden; }
  .dept-bar-fill { height: 100%; border-radius: 4px; }
  .dept-bar-val { font-size: 12px; color: var(--text); min-width: 60px; text-align: right; }

  @media (max-width: 1100px) {
    .stats-grid { grid-template-columns: repeat(3, 1fr); }
    .charts-grid, .bottom-grid { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>

<div class="header">
  <div class="header-left">
    <h1><i class="ti ti-database" style="color:#6c63ff;margin-right:8px"></i>Oracle 23ai Admin Dashboard</h1>
    <p>Real-time enterprise analytics &mdash; {{ stats.emp_count }} employees across {{ stats.dept_count }} departments</p>
  </div>
  <div class="header-right">
    <div class="badge-live">LIVE</div>
    <a href=href="https://ask-my-database-866872323487.northamerica-northeast1.run.app" class="btn-link" target="_blank"><i class="ti ti-message-circle"></i> AI Chat</a>
    <a href="https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app" class="btn-link" target="_blank"><i class="ti ti-plug"></i> MCP</a>
    <a href="https://github.com/kjosh2008/ask-my-database" class="btn-link" target="_blank"><i class="ti ti-brand-github"></i> GitHub</a>
  </div>
</div>

<div class="container">

  <!-- Stats -->
  <div class="section-title">Key Metrics</div>
  <div class="stats-grid">
    <div class="stat-card">
      <div class="stat-icon"><i class="ti ti-users"></i></div>
      <div class="stat-value">{{ stats.emp_count }}</div>
      <div class="stat-label">Active Employees</div>
    </div>
    <div class="stat-card">
      <div class="stat-icon"><i class="ti ti-currency-dollar"></i></div>
      <div class="stat-value">${{ "{:,.0f}".format(stats.avg_salary) }}</div>
      <div class="stat-label">Avg Salary</div>
    </div>
    <div class="stat-card">
      <div class="stat-icon"><i class="ti ti-building"></i></div>
      <div class="stat-value">{{ stats.dept_count }}</div>
      <div class="stat-label">Departments</div>
    </div>
    <div class="stat-card">
      <div class="stat-icon"><i class="ti ti-rocket"></i></div>
      <div class="stat-value">{{ stats.active_projects }}</div>
      <div class="stat-label">Active Projects</div>
    </div>
    <div class="stat-card">
      <div class="stat-icon"><i class="ti ti-star"></i></div>
      <div class="stat-value">{{ stats.avg_rating }}</div>
      <div class="stat-label">Avg Performance</div>
    </div>
    <div class="stat-card">
      <div class="stat-icon"><i class="ti ti-wallet"></i></div>
      <div class="stat-value">${{ "{:,.0f}".format(stats.total_budget / 1000) }}K</div>
      <div class="stat-label">Total Budget</div>
    </div>
  </div>

  <!-- Charts -->
  <div class="section-title">Analytics</div>
  <div class="charts-grid">
    <div class="chart-card">
      <div class="chart-header">
        <div>
          <div class="chart-title">Budget by Department</div>
          <div class="chart-sub">Annual allocation</div>
        </div>
      </div>
      <div style="position:relative;height:220px;">
        <canvas id="budgetChart" role="img" aria-label="Bar chart showing budget by department"></canvas>
      </div>
    </div>
    <div class="chart-card">
      <div class="chart-header">
        <div>
          <div class="chart-title">Avg Salary by Department</div>
          <div class="chart-sub">Compensation overview</div>
        </div>
      </div>
      <div style="position:relative;height:220px;">
        <canvas id="salaryChart" role="img" aria-label="Bar chart showing average salary by department"></canvas>
      </div>
    </div>
  </div>

  <!-- Employee Table -->
  <div class="section-title">Workforce</div>
  <div class="table-card">
    <div class="table-header">
      <div class="table-title"><i class="ti ti-users" style="margin-right:6px;color:#6c63ff"></i>All Employees</div>
      <div class="count-badge">{{ employees|length }} total</div>
    </div>
    <table>
      <thead>
        <tr>
          <th>Name</th><th>Job Title</th><th>Department</th>
          <th>Salary</th><th>Rating</th><th>Status</th>
        </tr>
      </thead>
      <tbody>
        {% for emp in employees %}
        <tr>
          <td class="name-cell">{{ emp.name }}</td>
          <td class="muted-cell">{{ emp.job }}</td>
          <td class="muted-cell">{{ emp.dept }}</td>
          <td style="font-weight:600;color:#00d4aa">${{ "{:,.0f}".format(emp.salary) }}</td>
          <td>
            <div class="rating-wrap">
              <div class="rating-bar"><div class="rating-fill" style="width:{{ (emp.rating/5)*100 }}%"></div></div>
              <span class="rating-num">{{ emp.rating }}</span>
            </div>
          </td>
          <td><span class="badge badge-active">{{ emp.status }}</span></td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>

  <!-- Bottom Grid -->
  <div class="bottom-grid">
    <div class="table-card">
      <div class="table-header">
        <div class="table-title"><i class="ti ti-trophy" style="margin-right:6px;color:#f59e0b"></i>Top Performers</div>
        <div class="count-badge">Top 5</div>
      </div>
      <table>
        <thead><tr><th>Name</th><th>Role</th><th>Rating</th></tr></thead>
        <tbody>
          {% for p in performers %}
          <tr>
            <td class="name-cell">{{ p.name }}</td>
            <td class="muted-cell">{{ p.job }}</td>
            <td style="color:#f59e0b;font-weight:700">{{ p.rating }} ★</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>

    <div class="table-card">
      <div class="table-header">
        <div class="table-title"><i class="ti ti-rocket" style="margin-right:6px;color:#6c63ff"></i>Projects</div>
        <div class="count-badge">{{ projects|length }} total</div>
      </div>
      <table>
        <thead><tr><th>Project</th><th>Dept</th><th>Budget</th><th>Status</th></tr></thead>
        <tbody>
          {% for p in projects %}
          <tr>
            <td class="name-cell" style="max-width:160px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{{ p.name }}</td>
            <td class="muted-cell">{{ p.dept[:8] }}</td>
            <td style="font-weight:600">${{ "{:,.0f}".format(p.budget/1000) }}K</td>
            <td><span class="badge {% if p.status == 'ACTIVE' %}badge-active{% else %}badge-completed{% endif %}">{{ p.status }}</span></td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>

  <!-- Salary Changes -->
  <div class="section-title">Compensation History</div>
  <div class="table-card">
    <div class="table-header">
      <div class="table-title"><i class="ti ti-trending-up" style="margin-right:6px;color:#00d4aa"></i>Recent Salary Changes</div>
      <div class="count-badge">Latest 10</div>
    </div>
    <table>
      <thead><tr><th>Employee</th><th>Previous</th><th>New Salary</th><th>Increase</th><th>Reason</th><th>Date</th></tr></thead>
      <tbody>
        {% for log in salary_changes %}
        <tr>
          <td class="name-cell">{{ log.name }}</td>
          <td class="salary-old">${{ "{:,.0f}".format(log.old_salary) }}</td>
          <td style="color:#00d4aa;font-weight:600">${{ "{:,.0f}".format(log.new_salary) }}</td>
          <td class="salary-up">+${{ "{:,.0f}".format(log.new_salary - log.old_salary) }}</td>
          <td class="muted-cell">{{ log.reason }}</td>
          <td class="muted-cell">{{ log.date }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>

</div>

<script>
const deptData = {{ dept_data | tojson }};
const palette = ['#6c63ff','#00d4aa','#f59e0b','#3b82f6','#ec4899','#10b981'];
const gridColor = 'rgba(255,255,255,0.05)';
const tickColor = '#7986cb';

const sharedOpts = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false } },
  scales: {
    y: {
      ticks: { color: tickColor, font: { size: 11 } },
      grid: { color: gridColor },
      border: { color: 'transparent' }
    },
    x: {
      ticks: { color: tickColor, font: { size: 11 }, maxRotation: 30 },
      grid: { display: false },
      border: { color: 'transparent' }
    }
  }
};

new Chart(document.getElementById('budgetChart'), {
  type: 'bar',
  data: {
    labels: deptData.map(d => d.dept.length > 12 ? d.dept.substring(0,12)+'...' : d.dept),
    datasets: [{
      data: deptData.map(d => d.budget),
      backgroundColor: palette,
      borderRadius: 6,
      borderSkipped: false
    }]
  },
  options: {
    ...sharedOpts,
    plugins: {
      legend: { display: false },
      tooltip: {
        callbacks: {
          label: ctx => ' $' + ctx.raw.toLocaleString()
        }
      }
    }
  }
});

new Chart(document.getElementById('salaryChart'), {
  type: 'bar',
  data: {
    labels: deptData.map(d => d.dept.length > 12 ? d.dept.substring(0,12)+'...' : d.dept),
    datasets: [{
      data: deptData.map(d => d.avg_salary),
      backgroundColor: palette.map(c => c + 'bb'),
      borderColor: palette,
      borderWidth: 1.5,
      borderRadius: 6,
      borderSkipped: false
    }]
  },
  options: {
    ...sharedOpts,
    plugins: {
      legend: { display: false },
      tooltip: {
        callbacks: {
          label: ctx => ' $' + Math.round(ctx.raw).toLocaleString()
        }
      }
    }
  }
});
</script>
</body>
</html>"""

@app.route("/")
def dashboard():
    return render_template_string(HTML,
        stats=get_stats(),
        dept_data=get_dept_data(),
        employees=get_employees(),
        performers=get_top_performers(),
        salary_changes=get_salary_changes(),
        projects=get_projects()
    )

if __name__ == "__main__":
    print("📊 Oracle 23ai Admin Dashboard starting...")
    print("👉 Open: http://localhost:8082")
    app.run(host="0.0.0.0", port=8082, debug=False)
