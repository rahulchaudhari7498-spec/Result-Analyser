import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from collections import defaultdict
from utils import convert_df_to_excel

def render_student_profile(student_history, analyzer):
    # PROFESSIONAL PROFILE CARD
    st.markdown(f"""
    <div class="profile-hero">
        <div class="profile-avatar"><i class="fas fa-user-graduate"></i></div>
        <div class="profile-info">
            <h2>{student_history['Name']}</h2>
            <p><i class="fas fa-id-card"></i> {student_history['PRN']} &nbsp;|&nbsp; <i class="fas fa-user"></i> {student_history['Mother']}</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if len(student_history['Results']) > 0:
        results_df = pd.DataFrame(student_history['Results'])
        
        # EXCEL EXPORT FOR STUDENT HISTORY
        c1, c2 = st.columns([8, 2])
        with c2:
            excel_data = convert_df_to_excel(results_df)
            st.download_button(
                label="📥 Download History (Excel)",
                data=excel_data,
                file_name=f"{student_history['Name']}_History.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="download_student_history"
            )

        # PREDICTION & FAILURE ALERTS
        predicted_sgpa = analyzer.predict_next_sgpa(student_history)
        
        failed_subjects_list = []
        for result in student_history['Results']:
            for sub in result.get('Subjects', []):
                grade = sub.get('Grade', '').upper()
                if grade in ['F', 'FF', 'FAIL']:
                    failed_subjects_list.append({
                        'Exam': result['Exam'],
                        'Subject': sub.get('Course Name', 'Unknown'),
                        'Grade': grade
                    })

        # Helper to render prediction card
        def render_prediction_card():
            st.markdown(f"""
            <div class="glass-card" style="border-left: 4px solid #818cf8; height: 100%; display: flex; align-items: center;">
                <div style="display: flex; align-items: center; gap: 15px;">
                    <div class="metric-icon" style="background: rgba(129, 140, 248, 0.2); color: #818cf8;"><i class="fas fa-crystal-ball"></i></div>
                    <div>
                        <div class="metric-label">SGPA Projection</div>
                        <div class="metric-value">{predicted_sgpa}</div>
                        <div style="font-size: 0.8rem; color: #94a3b8; margin-top: 5px;">Based on performance trend</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Helper to render failure card
        def render_failure_card():
            fail_items = "".join([f"""
                <div style="display: flex; justify-content: space-between; padding: 8px; background: rgba(255,255,255,0.05); border-radius: 6px; margin-bottom: 6px;">
                    <span style="color: #e2e8f0; font-size: 0.85rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 70%;" title="{item['Subject']}">{item['Subject']}</span>
                    <span style="color: #f87171; font-weight: 700; font-size: 0.85rem;">{item['Grade']} <span style="color: #64748b; font-weight: 400; font-size: 0.7rem;">({item['Exam'].split(' ')[0]})</span></span>
                </div>""" for item in failed_subjects_list])
            
            st.markdown(f"""
            <div class="glass-card" style="border-left: 4px solid #f87171; background: rgba(248, 113, 113, 0.05); height: 100%;">
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                    <i class="fas fa-exclamation-triangle" style="color: #f87171;"></i>
                    <h5 style="color: #f87171; margin: 0; font-size: 1rem;">Subject Failure Alerts</h5>
                </div>
                <div style="max-height: 120px; overflow-y: auto; padding-right: 5px;">{fail_items}</div>
            </div>
            """, unsafe_allow_html=True)

        if predicted_sgpa is not None and failed_subjects_list:
            c1, c2 = st.columns(2)
            with c1: render_prediction_card()
            with c2: render_failure_card()
        elif predicted_sgpa is not None:
            render_prediction_card()
        elif failed_subjects_list:
            render_failure_card()
        
        if not results_df.empty:
            st.markdown("### <i class='fas fa-chart-line'></i> Academic Progression", unsafe_allow_html=True)
            
            # SUBJECT GRADE PERFORMANCE (Height based)
            grade_point_map = {
                'O': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C': 5, 'P': 4, 
                'F': 3, 'FF': 3, 'FAIL': 3, 'Fail': 3, 'AB': 2, 'ABS': 2, 'IC': 2
            }
            
            subject_data = []
            for result in student_history['Results']:
                exam = result.get('Exam', '')
                for sub in result.get('Subjects', []):
                    name = sub.get('Course Name', sub.get('Course Code', 'Unknown'))
                    grade = sub.get('Grade', 'IC').strip()
                    gp = grade_point_map.get(grade, 0)
                    subject_data.append({
                        'Course Name': name,
                        'Grade': grade,
                        'Grade Point': gp,
                        'Exam': exam
                    })
            
            perf_df = pd.DataFrame(subject_data)

            if not perf_df.empty:
                st.markdown("#### <i class='fas fa-chart-bar'></i> Subject Performance Analysis", unsafe_allow_html=True)
                
                grade_colors = {
                    'O': '#27ae60', 'A+': '#2ecc71', 'A': '#58d68d', 
                    'B+': '#3498db', 'B': '#5dade2', 'C': '#aed6f1', 
                    'P': '#bdc3c7', 'F': '#ef4444', 'FF': '#ef4444', 
                    'Fail': '#ef4444', 'AB': '#94a3b8', 'ABS': '#94a3b8', 'IC': '#94a3b8'
                }
                
                fig_trend = px.bar(
                    perf_df, x='Course Name', y='Grade Point', color='Grade', 
                    title='Subject Grades (Height indicates performance)',
                    hover_data=['Exam', 'Grade'],
                    color_discrete_map=grade_colors,
                    template="plotly_dark",
                    barmode='group'
                )
                fig_trend.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", 
                    plot_bgcolor="rgba(0,0,0,0)",
                    bargap=0.15,
                    yaxis=dict(
                        tickmode='array',
                        tickvals=[2, 3, 4, 5, 6, 7, 8, 9, 10],
                        ticktext=['AB', 'Fail', 'Pass', 'C', 'B', 'B+', 'A', 'A+', 'O'],
                        title='Grade'
                    )
                )
                st.plotly_chart(fig_trend, use_container_width=True)
            
            # SGPA LINE CHART
            fig = px.line(results_df, x='Exam', y='SGPA', markers=True, title="SGPA Growth", range_y=[0, 10], template="plotly_dark")
            fig.update_traces(line_color='#00d4ff')
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("### <i class='fas fa-layer-group'></i> Semester Snapshots", unsafe_allow_html=True)
            
            cols = st.columns(3)
            for idx, result in enumerate(student_history['Results']):
                with cols[idx % 3]:
                    status_color = "#4ade80" if result['Result'] == 'Pass' else "#f87171"
                    bg_color = "rgba(74, 222, 128, 0.1)" if result['Result'] == 'Pass' else "rgba(248, 113, 113, 0.1)"
                    
                    st.markdown(f"""
                    <div class="glass-card" style="padding: 20px; border-left: 4px solid {status_color}; margin-bottom: 15px;">
                        <div style="font-weight: 700; font-size: 0.9rem; color: #e2e8f0; margin-bottom: 10px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="{result['Exam']}">{result['Exam']}</div>
                        <div style="display: flex; justify-content: space-between; align-items: flex-end;">
                            <div>
                                <div style="font-size: 0.7rem; color: #94a3b8; text-transform: uppercase;">SGPA</div>
                                <div style="font-size: 1.6rem; font-weight: 800; color: {status_color}; line-height: 1;">{result['SGPA']}</div>
                            </div>
                            <div style="text-align: right;">
                                <div style="font-size: 0.7rem; color: #94a3b8; text-transform: uppercase;">Result</div>
                                <div style="font-size: 0.9rem; font-weight: 600; color: #f8fafc; background: {bg_color}; padding: 2px 8px; border-radius: 4px;">{result['Result']}</div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            
            st.markdown("### <i class='fas fa-file-contract'></i> Detailed Transcripts", unsafe_allow_html=True)
            for i, result in enumerate(student_history['Results']):
                with st.expander(f"{result['Exam']} (SGPA: {result['SGPA']})"):
                    c1, c2 = st.columns([3, 1])
                    with c1: st.markdown(f"**Seat No:** `{result['Seat']}`")
                    with c2: st.markdown(f"**Credits:** `{result['Credits']}`")
                    
                    if result['Subjects']:
                        sub_df = pd.DataFrame(result['Subjects'])
                        st.dataframe(sub_df, use_container_width=True, hide_index=True)
                        
                        # EXCEL EXPORT FOR INDIVIDUAL SEMESTER
                        sem_excel = convert_df_to_excel(sub_df)
                        st.download_button(
                            label=f"📥 Download Transcript",
                            data=sem_excel,
                            file_name=f"{student_history['Name']}_{result['Exam']}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            key=f"dl_sem_{i}"
                        )
    else:
        st.info("No detailed result history available.")

def render_overview_dashboard(analyzer, key_prefix="overview"):
    st.markdown("### <i class='fas fa-tachometer-alt'></i> Performance Overview", unsafe_allow_html=True)
    summary = analyzer.get_result_summary()
    
    # CUSTOM HTML METRIC CARDS
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="metric-box"><div class="metric-icon"><i class="fas fa-users"></i></div><div class="metric-label">Total Students</div><div class="metric-value">{summary['total_students']}</div></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-box"><div class="metric-icon" style="color: #4ade80; background: rgba(74, 222, 128, 0.15);"><i class="fas fa-check-circle"></i></div><div class="metric-label">Passed</div><div class="metric-value">{summary['passed_students']}</div></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="metric-box"><div class="metric-icon" style="color: #f87171; background: rgba(248, 113, 113, 0.15);"><i class="fas fa-times-circle"></i></div><div class="metric-label">Failed</div><div class="metric-value">{summary['failed_students']}</div></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="metric-box"><div class="metric-icon" style="color: #fbbf24; background: rgba(251, 191, 36, 0.15);"><i class="fas fa-chart-bar"></i></div><div class="metric-label">Avg SGPA</div><div class="metric-value">{summary['average_sgpa']}</div></div>""", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    c1, c2 = st.columns(2)
    with c1:
        valid_students = [s for s in analyzer.students_data if s.get('Has Valid SGPA')]
        sgpas = [s['SGPA'] for s in valid_students]
        if sgpas:
            fig = px.histogram(x=sgpas, nbins=20, title="SGPA Distribution", color_discrete_sequence=['#00d4ff'], template="plotly_dark")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
    with c2:
        labels = ['Pass', 'Fail']
        values = [summary['passed_students'], summary['failed_students']]
        fig = px.pie(values=values, names=labels, title="Pass/Fail Ratio", color=labels, color_discrete_map={'Pass':'#00ff9d', 'Fail':'#ff4b4b'}, template="plotly_dark")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    # Export Summary Data
    summary_df = pd.DataFrame([summary])
    excel_data = convert_df_to_excel(summary_df)
    st.download_button(
        label="📥 Download Overview Stats",
        data=excel_data,
        file_name="Class_Overview.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key=f"{key_prefix}_dl_overview"
    )

def render_top_performers(analyzer, key_prefix="top"):
    st.markdown("### <i class='fas fa-trophy'></i> Top Performers", unsafe_allow_html=True)
    top_students = analyzer.get_top_students(50) 
    if top_students:
        df = pd.DataFrame(top_students)
        display_cols = ['Seat No', 'Name', 'SGPA', 'Result Status', 'Passed Subjects']
        st.dataframe(df[display_cols].head(10), use_container_width=True)
        
        # EXPORT
        excel_data = convert_df_to_excel(df[display_cols])
        st.download_button(
            label="📥 Download Top Performers List (Excel)",
            data=excel_data,
            file_name="Top_Performers.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key=f"{key_prefix}_dl_top"
        )

def render_failed_analysis(analyzer, key_prefix="fail"):
    st.markdown("### <i class='fas fa-user-times'></i> Failure Analysis", unsafe_allow_html=True)
    failed = analyzer.get_failed_students()
    if not failed:
        st.success("🎉 All students passed!")
        return

    # Process failed subjects for each student to display names
    failed_report = []
    for s in failed:
        failed_subs = [sub.get('Course Name', 'Unknown') for sub in s.get('Subjects', []) 
                       if sub.get('Grade') in ['F', 'FF', 'AB', 'IC', 'ABS']]
        s_copy = s.copy()
        s_copy['Failed Subjects'] = ", ".join(failed_subs) if failed_subs else "N/A"
        failed_report.append(s_copy)

    df = pd.DataFrame(failed_report)
    display_cols = ['Seat No', 'Name', 'SGPA_Raw', 'Passed Subjects', 'Failed Subjects']
    st.dataframe(df[display_cols], use_container_width=True)

    # EXPORT
    excel_data = convert_df_to_excel(df[display_cols])
    st.download_button(
        label="📥 Download Failed Students List (Excel)",
        data=excel_data,
        file_name="Failed_Students.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key=f"{key_prefix}_dl_fail"
    )

def render_subject_summary(analyzer, key_prefix="sub"):
    st.markdown("### <i class='fas fa-book'></i> Subject-wise Grade Distribution", unsafe_allow_html=True)
    
    summary_list = analyzer.get_subject_grade_summary()
    if not summary_list:
        st.info("No detailed subject data available.")
        return
        
    df = pd.DataFrame(summary_list)
    if 'Failure Rate (%)' in df.columns:
        df = df.sort_values(by='Failure Rate (%)', ascending=False)
    
    # Student Filter
    student_names = ["All Students"] + sorted(list(set([s.get('Name', 'Unknown') for s in analyzer.students_data])))
    selected_student = st.selectbox("Filter Subjects by Student", student_names, key=f"{key_prefix}_student_filter")
    
    if selected_student != "All Students":
        student = next((s for s in analyzer.students_data if s.get('Name') == selected_student), None)
        if student:
            student_subjects = [sub.get('Course Name') for sub in student.get('Subjects', [])]
            df = df[df['Course Name'].isin(student_subjects)]
    
    st.markdown("#### <i class='fas fa-sort-amount-down'></i> Critical Subjects (Highest Failure Rates)", unsafe_allow_html=True)
    
    # Dynamic column selection
    cols = [c for c in ['Course Name', 'Total Students', 'O', 'A+', 'A', 'B+', 'B', 'C', 'P', 'F', 'Failure Rate (%)'] if c in df.columns]
    st.dataframe(df[cols].head(10), use_container_width=True)

    st.markdown("---")
    
    # Chart
    plot_grades = ['O', 'A+', 'A', 'B+', 'B', 'C', 'P', 'F']
    plot_grades = [g for g in plot_grades if g in df.columns]
    
    if plot_grades:
        plot_df_source = df[['Course Name'] + plot_grades].copy()
        plot_df_long = plot_df_source.melt(id_vars=['Course Name'], value_vars=plot_grades, var_name='Grade', value_name='Count')
        plot_df_long = plot_df_long[plot_df_long['Count'] > 0]
        
        grade_colors = {
            'O': '#27ae60', 'A+': '#2ecc71', 'A': '#58d68d', 
            'B+': '#3498db', 'B': '#5dade2', 'C': '#aed6f1', 
            'P': '#bdc3c7', 'F': '#ef4444'
        }

        top_subjects_list = df['Course Name'].tolist()[:15]
        plot_df_long_filtered = plot_df_long[plot_df_long['Course Name'].isin(top_subjects_list)]

        if not plot_df_long_filtered.empty:
            fig = px.bar(
                plot_df_long_filtered, x='Course Name', y='Count', color='Grade',
                category_orders={"Grade": plot_grades},
                color_discrete_map=grade_colors,
                title="Grade Count by Course Name (Top 15 Subjects)",
                template="plotly_dark"
            )
            fig.update_layout(
                xaxis={'categoryorder': 'array', 'categoryarray': top_subjects_list}, 
                paper_bgcolor="rgba(0,0,0,0)", 
                plot_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig, use_container_width=True)
            
    # Export
    excel_data = convert_df_to_excel(df)
    st.download_button(
        label="📥 Download Subject Analysis",
        data=excel_data,
        file_name="Subject_Analysis.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key=f"{key_prefix}_dl_sub"
    )

    st.markdown("---")
    st.markdown("### 🔬 Individual Subject Analysis", unsafe_allow_html=True)
    
    subject_names = sorted(df['Course Name'].unique().tolist())
    if subject_names:
        selected_subject = st.selectbox("Select Subject to Analyze", subject_names, key=f"{key_prefix}_subject_select")
    else:
        selected_subject = None
    
    if selected_subject:
        # Filter data for selected subject
        sub_stats = df[df['Course Name'] == selected_subject].iloc[0]
        
        # Metrics
        c1, c2, c3, c4 = st.columns(4)
        with c1: st.markdown(f"""<div class="metric-box"><div class="metric-label">Total Students</div><div class="metric-value">{sub_stats['Total Students']}</div></div>""", unsafe_allow_html=True)
        
        passed = sub_stats['Total Students'] - sub_stats['F']
        pass_rate = (passed / sub_stats['Total Students'] * 100) if sub_stats['Total Students'] > 0 else 0
        with c2: st.markdown(f"""<div class="metric-box"><div class="metric-label">Pass Rate</div><div class="metric-value">{pass_rate:.1f}%</div></div>""", unsafe_allow_html=True)
        
        with c3: st.markdown(f"""<div class="metric-box"><div class="metric-label">Failures</div><div class="metric-value">{sub_stats['F']}</div></div>""", unsafe_allow_html=True)
        
        # Find highest grade achieved
        grades_order = ['O', 'A+', 'A', 'B+', 'B', 'C', 'P']
        highest_grade = 'N/A'
        for g in grades_order:
            if g in sub_stats and sub_stats[g] > 0:
                highest_grade = g
                break
        with c4: st.markdown(f"""<div class="metric-box"><div class="metric-label">Top Grade</div><div class="metric-value">{highest_grade}</div></div>""", unsafe_allow_html=True)

        # Grade Distribution Chart for this subject
        st.markdown(f"#### 📊 Grade Distribution for {selected_subject}")
        plot_grades = ['O', 'A+', 'A', 'B+', 'B', 'C', 'P', 'F']
        subject_grades_data = {g: sub_stats.get(g, 0) for g in plot_grades if g in sub_stats}
        
        if subject_grades_data:
            fig_sub = px.bar(
                x=list(subject_grades_data.keys()), 
                y=list(subject_grades_data.values()),
                labels={'x': 'Grade', 'y': 'Count'},
                title=f"Grade Distribution - {selected_subject}",
                template="plotly_dark",
                color=list(subject_grades_data.keys()),
                color_discrete_map={
                    'O': '#27ae60', 'A+': '#2ecc71', 'A': '#58d68d', 
                    'B+': '#3498db', 'B': '#5dade2', 'C': '#aed6f1', 
                    'P': '#bdc3c7', 'F': '#ef4444'
                }
            )
            fig_sub.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
            st.plotly_chart(fig_sub, use_container_width=True)

        # Topper List Table
        st.markdown(f"#### 🏆 Top Performers in {selected_subject}")
        
        subject_students = []
        failed_subject_students = []
        for s in analyzer.students_data:
            for sub in s.get('Subjects', []):
                if sub.get('Course Name') == selected_subject:
                    grade = sub.get('Grade')
                    student_info = {'Seat No': s.get('Seat No'), 'Name': s.get('Name'), 'Grade': grade, 'PRN': s.get('PRN'), 'SGPA': s.get('SGPA', 0)}
                    subject_students.append(student_info)
                    if grade in ['F', 'FF', 'AB', 'IC', 'ABS']:
                        failed_subject_students.append(student_info)
        
        if subject_students:
            df_sub_students = pd.DataFrame(subject_students)
            grade_priority = {g: i for i, g in enumerate(['O', 'A+', 'A', 'B+', 'B', 'C', 'P', 'F', 'FF', 'Fail', 'AB', 'ABS'])}
            df_sub_students['Grade_Rank'] = df_sub_students['Grade'].map(lambda x: grade_priority.get(x, 100))
            
            # Sort by Grade (Ascending Rank) then SGPA (Descending)
            df_sub_students = df_sub_students.sort_values(by=['Grade_Rank', 'SGPA'], ascending=[True, False])
            toppers_df = df_sub_students.head(10).drop(columns=['Grade_Rank'])
            
            st.dataframe(toppers_df, use_container_width=True)
            
            excel_data = convert_df_to_excel(toppers_df)
            st.download_button(
                label=f"📥 Download {selected_subject} Toppers",
                data=excel_data,
                file_name=f"{selected_subject}_Toppers.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"{key_prefix}_dl_sub_toppers"
            )

        # Failed Students List Table
        st.markdown(f"#### ❌ Students who failed in {selected_subject}")
        if failed_subject_students:
            df_failed_sub = pd.DataFrame(failed_subject_students)
            st.dataframe(df_failed_sub, use_container_width=True)
            
            excel_data_failed = convert_df_to_excel(df_failed_sub)
            st.download_button(
                label=f"📥 Download {selected_subject} Failed List",
                data=excel_data_failed,
                file_name=f"{selected_subject}_Failed_Students.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"{key_prefix}_dl_sub_failed"
            )
        else:
            st.success(f"No students failed in {selected_subject}! 🎉")

def render_detailed_data(analyzer, key_prefix="detailed"):
    st.markdown("### <i class='fas fa-list'></i> Complete Student Registry", unsafe_allow_html=True)
    df = pd.DataFrame([ {k:v for k,v in s.items() if k!='Subjects'} for s in analyzer.students_data ])
    
    c1, c2, c3 = st.columns(3)
    with c1: 
        min_sgpa = st.slider("Filter by Min SGPA", 0.0, 10.0, 0.0, key=f'{key_prefix}_min_sgpa_slider') 
    with c2: 
        status = st.selectbox("Filter by Status", ["All", "Pass", "Fail"], key=f'{key_prefix}_status_select') 
    with c3: 
        sort_order = st.selectbox("Sort Order", ["High to Low", "Low to High"], key=f'{key_prefix}_sort_select') 
        
    filtered = df[df['SGPA'] >= min_sgpa]
    if status != "All": filtered = filtered[filtered['Result Status'] == status]
    if sort_order == "High to Low": filtered = filtered.sort_values(by='SGPA', ascending=False)
    else: filtered = filtered.sort_values(by='SGPA', ascending=True)
    
    st.dataframe(filtered, use_container_width=True)

    # EXPORT
    excel_data = convert_df_to_excel(filtered)
    st.download_button(
        label="📥 Download Filtered Data (Excel)",
        data=excel_data,
        file_name="Detailed_Student_Data.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key=f"{key_prefix}_dl_detailed"
    )

def render_college_overview(fm):
    st.markdown("### 🏛️ Institutional Performance Overview", unsafe_allow_html=True)
    
    with st.spinner("Aggregating institutional data..."):
        files = fm.get_all_result_files()
    
    if not files:
        st.info("No data available. Upload result files to see analytics.")
        return

    # --- AGGREGATION LOGIC ---
    dept_stats = defaultdict(lambda: {'total': 0, 'passed': 0, 'sgpa_sum': 0, 'sgpa_count': 0, 'files': 0})
    year_stats = defaultdict(lambda: {'total': 0, 'passed': 0})
    
    total_students = 0
    total_passed = 0
    total_sgpa_sum = 0
    total_sgpa_count = 0
    
    for f in files:
        dept = f.get('department', 'Uncategorized')
        year = f.get('year', 'Unknown')
        summary = f.get('summary', {})
        count = f.get('total_students', 0)
        passed = summary.get('passed_students', 0) if summary else 0
        avg_sgpa = summary.get('average_sgpa', 0) if summary else 0
        
        total_students += count
        total_passed += passed
        if count > 0:
            total_sgpa_sum += (avg_sgpa * count)
            total_sgpa_count += count
        dept_stats[dept]['total'] += count
        dept_stats[dept]['passed'] += passed
        if count > 0:
            dept_stats[dept]['sgpa_sum'] += (avg_sgpa * count)
            dept_stats[dept]['sgpa_count'] += count
        year_stats[year]['total'] += count
        year_stats[year]['passed'] += passed

    # Calculations
    overall_pass_rate = (total_passed / total_students * 100) if total_students else 0
    overall_avg_sgpa = (total_sgpa_sum / total_sgpa_count) if total_sgpa_count else 0
    
    # --- UI RENDERING ---
    
    # 1. Global Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="metric-box"><div class="metric-icon"><i class="fas fa-university"></i></div><div class="metric-label">Total Students</div><div class="metric-value">{total_students}</div></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-box"><div class="metric-icon" style="color:#4ade80"><i class="fas fa-graduation-cap"></i></div><div class="metric-label">Overall Pass Rate</div><div class="metric-value">{overall_pass_rate:.1f}%</div></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="metric-box"><div class="metric-icon" style="color:#fbbf24"><i class="fas fa-star"></i></div><div class="metric-label">Institutional Avg SGPA</div><div class="metric-value">{overall_avg_sgpa:.2f}</div></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="metric-box"><div class="metric-icon" style="color:#818cf8"><i class="fas fa-file-alt"></i></div><div class="metric-label">Exams Analyzed</div><div class="metric-value">{len(files)}</div></div>""", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 2. Departmental Analysis
    st.markdown("#### 🏢 Department-wise Performance")
    
    dept_data = []
    for d, stats in dept_stats.items():
        pass_rate = (stats['passed'] / stats['total'] * 100) if stats['total'] else 0
        avg_sgpa = (stats['sgpa_sum'] / stats['sgpa_count']) if stats['sgpa_count'] else 0
        dept_data.append({'Department': d, 'Pass Rate (%)': round(pass_rate, 1), 'Avg SGPA': round(avg_sgpa, 2), 'Students': stats['total']})
    
    df_dept = pd.DataFrame(dept_data)
    
    if not df_dept.empty:
        c1, c2 = st.columns(2)
        with c1:
            fig_pass = px.bar(df_dept, x='Department', y='Pass Rate (%)', color='Department', title="Pass Percentage by Dept", template="plotly_dark")
            fig_pass.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
            st.plotly_chart(fig_pass, use_container_width=True)
        
        with c2:
            fig_sgpa = px.bar(df_dept, x='Department', y='Avg SGPA', color='Department', title="Average SGPA by Dept", template="plotly_dark")
            fig_sgpa.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
            st.plotly_chart(fig_sgpa, use_container_width=True)
            
    # 3. Year-wise Analysis
    st.markdown("#### 📅 Year-wise Progression")
    year_data = []
    for y, stats in year_stats.items():
        pass_rate = (stats['passed'] / stats['total'] * 100) if stats['total'] else 0
        year_data.append({'Year': y, 'Pass Rate (%)': round(pass_rate, 1), 'Students': stats['total']})
    
    df_year = pd.DataFrame(year_data)
    year_order = {'FE': 1, 'SE': 2, 'TE': 3, 'BE': 4}
    df_year['Order'] = df_year['Year'].map(lambda x: year_order.get(x, 5))
    df_year = df_year.sort_values('Order')
    
    if not df_year.empty:
        fig_year = px.line(df_year, x='Year', y='Pass Rate (%)', markers=True, title="Pass Rate Trend across Years", template="plotly_dark")
        fig_year.update_traces(line_color='#a855f7', line_width=4)
        fig_year.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_range=[0, 100])
        st.plotly_chart(fig_year, use_container_width=True)

def render_advanced_analytics(analyzer, key_prefix="adv"):
    st.markdown("### 📈 Advanced Statistical Analysis", unsafe_allow_html=True)
    
    # 1. SGPA Statistics
    valid_students = [s for s in analyzer.students_data if s.get('Has Valid SGPA')]
    sgpas = [s['SGPA'] for s in valid_students]
    
    if sgpas:
        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("##### SGPA Distribution Statistics")
            st.write(f"**Mean SGPA:** {np.mean(sgpas):.2f}")
            st.write(f"**Median SGPA:** {np.median(sgpas):.2f}")
            try:
                mode_val = float(max(set(sgpas), key=sgpas.count))
                st.write(f"**Mode SGPA:** {mode_val:.2f}")
            except:
                st.write("**Mode SGPA:** N/A")
            st.write(f"**Standard Deviation:** {np.std(sgpas):.2f}")
            st.write(f"**Range:** {np.min(sgpas)} - {np.max(sgpas)}")
            
            p90 = np.percentile(sgpas, 90)
            p10 = np.percentile(sgpas, 10)
            st.markdown("---")
            st.write(f"**Top 10% Cutoff:** > {p90:.2f}")
            st.write(f"**Bottom 10% Cutoff:** < {p10:.2f}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with c2:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            fig_box = px.box(y=sgpas, title="SGPA Box Plot", template="plotly_dark")
            fig_box.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_box, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

    # 2. Subject Heatmap
    st.markdown("### 🔥 Subject Grade Heatmap", unsafe_allow_html=True)
    summary_list = analyzer.get_subject_grade_summary()
    if summary_list:
        df_sub = pd.DataFrame(summary_list)
        grades = ['O', 'A+', 'A', 'B+', 'B', 'C', 'P', 'F']
        available_grades = [g for g in grades if g in df_sub.columns]
        
        if available_grades:
            heatmap_data = df_sub.set_index('Course Name')[available_grades]
            fig_heat = px.imshow(
                heatmap_data, 
                labels=dict(x="Grade", y="Subject", color="Count"),
                x=available_grades,
                title="Grade Concentration Heatmap",
                template="plotly_dark",
                aspect="auto",
                color_continuous_scale='Viridis'
            )
            fig_heat.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_heat, use_container_width=True)

def render_bi_dashboard(analyzer, key_prefix="bi"):
    from collections import Counter
    # Apply local light style overrides for BI Dashboard only
    st.markdown("""
    <style>
        .bi-container {
            background-color: #f0f8ff !important;
            padding: 20px;
            border-radius: 16px;
        }
        .bi-title-container {
            background-color: #e6f2ff;
            border: 2px solid #b3d7ff;
            border-radius: 12px;
            padding: 15px;
            margin-bottom: 25px;
            text-align: center;
        }
        .bi-title-text {
            color: #0b3c5d !important;
            font-size: 2rem !important;
            font-weight: 800 !important;
            margin: 0 !important;
        }
        .bi-tile {
            background-color: #ffffff !important;
            border: 1px solid #dcdcdc !important;
            border-radius: 8px !important;
            padding: 15px !important;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05) !important;
            margin-bottom: 20px;
        }
        .bi-tile-title {
            color: #333333 !important;
            font-size: 1rem !important;
            font-weight: 700 !important;
            margin-bottom: 12px !important;
            text-align: center;
            border-bottom: 1px solid #eee;
            padding-bottom: 5px;
        }
        .bi-kpi-card {
            background-color: #ffffff;
            border: 1px solid #dcdcdc;
            border-radius: 8px;
            padding: 15px;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            margin-bottom: 15px;
        }
        .bi-kpi-value {
            color: #0b3c5d;
            font-size: 2.8rem;
            font-weight: 800;
            line-height: 1.1;
        }
        .bi-kpi-label {
            color: #666666;
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
        }
        .bi-student-badge {
            background-color: #e6f2ff;
            border-left: 4px solid #0056b3;
            padding: 12px;
            border-radius: 4px;
            margin-top: 10px;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="bi-title-container"><h2 class="bi-title-text">Smart Result Analysis with Interactive Dashboard System</h2></div>', unsafe_allow_html=True)

    # Calculate Data
    total_students = len(analyzer.students_data)
    summary = analyzer.get_result_summary()
    passed = summary.get('passed_students', 0)
    failed = summary.get('failed_students', 0)

    # 1. Row 1: Credits Histogram | KPI + Sparkline | PRN Filter
    r1_col1, r1_col2, r1_col3 = st.columns([4, 3, 3])

    with r1_col1:
        st.markdown('<div class="bi-tile">', unsafe_allow_html=True)
        st.markdown('<div class="bi-tile-title">Credits of Student</div>', unsafe_allow_html=True)
        credits_list = [s.get('Credits', 0) for s in analyzer.students_data]
        if credits_list:
            credits_counts = Counter(credits_list)
            df_credits = pd.DataFrame(list(credits_counts.items()), columns=['Credits', 'Count']).sort_values('Credits')
            fig_credits = px.bar(df_credits, x='Credits', y='Count', text='Count', template="plotly_white")
            fig_credits.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=10, r=10, t=10, b=10),
                height=220,
                xaxis=dict(title="Credits", showgrid=True, gridcolor='#f1f5f9'),
                yaxis=dict(title="No. of Name", showgrid=True, gridcolor='#f1f5f9')
            )
            fig_credits.update_traces(marker_color='#0b3c5d', textposition='outside')
            st.plotly_chart(fig_credits, use_container_width=True, config={'displayModeBar': False})
        else:
            st.info("No credit data.")
        st.markdown('</div>', unsafe_allow_html=True)

    with r1_col2:
        st.markdown(f"""
        <div class="bi-kpi-card">
            <div class="bi-kpi-value">{total_students}</div>
            <div class="bi-kpi-label">No. of student</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="bi-tile" style="padding: 10px !important;">', unsafe_allow_html=True)
        st.markdown('<div class="bi-tile-title" style="margin-bottom: 5px !important;">Student Count by Passed Subjects</div>', unsafe_allow_html=True)
        passed_subs = [s.get('Passed Subjects', 0) for s in analyzer.students_data]
        if passed_subs:
            passed_counts = Counter(passed_subs)
            df_passed = pd.DataFrame(list(passed_counts.items()), columns=['Passed Subjects', 'Count']).sort_values('Passed Subjects')
            fig_passed = px.line(df_passed, x='Passed Subjects', y='Count', markers=True, template="plotly_white")
            fig_passed.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=10, r=10, t=5, b=5),
                height=110,
                xaxis=dict(showgrid=False, title=None),
                yaxis=dict(showgrid=False, visible=False)
            )
            fig_passed.update_traces(line_color='#0b3c5d', marker=dict(size=6, color='#0056b3'))
            st.plotly_chart(fig_passed, use_container_width=True, config={'displayModeBar': False})
        st.markdown('</div>', unsafe_allow_html=True)

    with r1_col3:
        st.markdown('<div class="bi-tile">', unsafe_allow_html=True)
        st.markdown('<div class="bi-tile-title">PRN & Seat No Filter</div>', unsafe_allow_html=True)
        prns = ["All"] + sorted([s.get('PRN', 'N/A') for s in analyzer.students_data if s.get('PRN') != 'Unknown'])
        selected_prn = st.selectbox("PRN", prns, key=f"{key_prefix}_bi_prn")
        seat_input = st.text_input("Enter Seat No", key=f"{key_prefix}_bi_seat", placeholder="e.g. S190230001")
        
        selected_student = None
        if selected_prn != "All":
            selected_student = next((s for s in analyzer.students_data if s.get('PRN') == selected_prn), None)
        elif seat_input:
            selected_student = next((s for s in analyzer.students_data if s.get('Seat No', '').lower() == seat_input.strip().lower()), None)
            
        if selected_student:
            st.markdown(f"""
            <div class="bi-student-badge">
                <strong style="color: #0b3c5d; font-size: 0.9rem;">{selected_student.get('Name')}</strong><br>
                <span style="font-size: 0.8rem; color: #555;">
                    SGPA: <b>{selected_student.get('SGPA')}</b><br>
                    Status: <b>{selected_student.get('Result Status')}</b><br>
                    Credits: <b>{selected_student.get('Credits')}</b>
                </span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown('<div style="height:70px; display:flex; align-items:center; justify-content:center; color:#999; font-size:0.8rem;">Select student to filter</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # 2. Row 2: Result Status Donut | Top 5 SGPA Pie
    r2_col1, r2_col2 = st.columns(2)

    with r2_col1:
        st.markdown('<div class="bi-tile">', unsafe_allow_html=True)
        st.markdown('<div class="bi-tile-title">Result Status</div>', unsafe_allow_html=True)
        df_status = pd.DataFrame({
            'Status': ['Pass', 'Fail'],
            'Count': [passed, failed]
        })
        fig_status = px.pie(
            df_status, names='Status', values='Count', hole=0.6,
            color='Status', color_discrete_map={'Pass': '#0056b3', 'Fail': '#99ccff'},
            template="plotly_white"
        )
        fig_status.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=10),
            height=250,
            legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5)
        )
        st.plotly_chart(fig_status, use_container_width=True, config={'displayModeBar': False})
        st.markdown('</div>', unsafe_allow_html=True)

    with r2_col2:
        st.markdown('<div class="bi-tile">', unsafe_allow_html=True)
        st.markdown('<div class="bi-tile-title">Top 5 SGPA of Student</div>', unsafe_allow_html=True)
        top_students = analyzer.get_top_students(5)
        if top_students:
            df_top5 = pd.DataFrame([
                {'Name': s.get('Name', 'Unknown'), 'SGPA': s.get('SGPA', 0)}
                for s in top_students
            ])
            fig_top5 = px.pie(df_top5, names='Name', values='SGPA', hole=0.4, template="plotly_white")
            fig_top5.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=10, r=10, t=10, b=10),
                height=250,
                legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5)
            )
            st.plotly_chart(fig_top5, use_container_width=True, config={'displayModeBar': False})
        else:
            st.info("No SGPA data.")
        st.markdown('</div>', unsafe_allow_html=True)

    # 3. Row 3: SGPA-wise Student Count | Top Three Name Line
    r3_col1, r3_col2 = st.columns(2)

    with r3_col1:
        st.markdown('<div class="bi-tile">', unsafe_allow_html=True)
        st.markdown('<div class="bi-tile-title">SGPA-wise Student Count</div>', unsafe_allow_html=True)
        valid_sgpas = [s.get('SGPA', 0) for s in analyzer.students_data if s.get('Has Valid SGPA')]
        if valid_sgpas:
            fig_sgpa_dist = px.histogram(x=valid_sgpas, nbins=15, template="plotly_white")
            fig_sgpa_dist.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=10, r=10, t=10, b=10),
                height=250,
                xaxis=dict(title="SGPA", showgrid=True, gridcolor='#f1f5f9'),
                yaxis=dict(title="Count of Student", showgrid=True, gridcolor='#f1f5f9')
            )
            fig_sgpa_dist.update_traces(marker_color='#0b3c5d')
            st.plotly_chart(fig_sgpa_dist, use_container_width=True, config={'displayModeBar': False})
        else:
            st.info("No valid SGPA data.")
        st.markdown('</div>', unsafe_allow_html=True)

    with r3_col2:
        st.markdown('<div class="bi-tile">', unsafe_allow_html=True)
        st.markdown('<div class="bi-tile-title">Top Three Name of Student</div>', unsafe_allow_html=True)
        top_3 = analyzer.get_top_students(3)
        if top_3:
            df_top3 = pd.DataFrame([
                {'Name': s.get('Name', 'Unknown'), 'SGPA': s.get('SGPA', 0)}
                for s in top_3
            ])
            fig_top3 = px.line(df_top3, x='Name', y='SGPA', markers=True, template="plotly_white")
            min_sg = df_top3['SGPA'].min() - 0.1
            max_sg = df_top3['SGPA'].max() + 0.1
            fig_top3.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=10, r=10, t=10, b=10),
                height=250,
                xaxis=dict(showgrid=True, gridcolor='#f1f5f9'),
                yaxis=dict(title="SGPA", showgrid=True, gridcolor='#f1f5f9', range=[min_sg, max_sg])
            )
            fig_top3.update_traces(line_color='#0b3c5d', marker=dict(size=8, color='#0056b3'))
            st.plotly_chart(fig_top3, use_container_width=True, config={'displayModeBar': False})
        else:
            st.info("No SGPA data.")
        st.markdown('</div>', unsafe_allow_html=True)

def render_best_ui(analyzer, key_prefix="best"):
    # Custom premium glassmorphic styling
    st.markdown("""
    <style>
        .best-container {
            margin-top: 10px;
        }
        .best-hero {
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(168, 85, 247, 0.15) 100%);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 24px;
            padding: 30px;
            text-align: center;
            margin-bottom: 30px;
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
        }
        .best-hero h1 {
            background: linear-gradient(90deg, #818cf8 0%, #c084fc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 2.2rem !important;
            font-weight: 800 !important;
            margin-bottom: 10px !important;
        }
        .best-hero p {
            color: #94a3b8 !important;
            font-size: 1rem;
            margin: 0;
        }
        .best-card {
            background: rgba(30, 41, 59, 0.4);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 20px;
            padding: 24px;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            margin-bottom: 24px;
            height: 100%;
        }
        .best-card-title {
            color: #f8fafc !important;
            font-size: 1.1rem !important;
            font-weight: 700 !important;
            margin-bottom: 20px !important;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .best-card-title i {
            color: #818cf8;
        }
        /* Podium Leaderboard Styling */
        .podium-container {
            display: flex;
            align-items: flex-end;
            justify-content: center;
            gap: 15px;
            padding: 20px 0;
            margin-top: 15px;
        }
        .podium-step {
            display: flex;
            flex-direction: column;
            align-items: center;
            flex: 1;
            border-radius: 12px 12px 0 0;
            padding: 15px 10px;
            text-align: center;
        }
        .podium-1 {
            background: linear-gradient(180deg, rgba(251, 191, 36, 0.2) 0%, rgba(251, 191, 36, 0.05) 100%);
            border: 1.5px solid #fbbf24;
            height: 160px;
            order: 2;
        }
        .podium-2 {
            background: linear-gradient(180deg, rgba(226, 232, 240, 0.2) 0%, rgba(226, 232, 240, 0.05) 100%);
            border: 1.5px solid #e2e8f0;
            height: 130px;
            order: 1;
        }
        .podium-3 {
            background: linear-gradient(180deg, rgba(245, 158, 11, 0.15) 0%, rgba(245, 158, 11, 0.05) 100%);
            border: 1.5px solid #f59e0b;
            height: 105px;
            order: 3;
        }
        .podium-badge {
            width: 32px;
            height: 32px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            margin-bottom: 8px;
            font-size: 0.9rem;
        }
        .badge-1 { background: #fbbf24; color: #000; box-shadow: 0 0 15px rgba(251, 191, 36, 0.4); }
        .badge-2 { background: #cbd5e1; color: #000; }
        .badge-3 { background: #d97706; color: #fff; }
        
        .podium-name {
            font-weight: 700;
            color: #f8fafc;
            font-size: 0.85rem;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            width: 100%;
        }
        .podium-val {
            font-weight: 800;
            color: #818cf8;
            font-size: 1.2rem;
            margin-top: 4px;
        }
        /* Custom Progress Bars */
        .progress-bar-container {
            margin-bottom: 12px;
        }
        .progress-bar-label {
            display: flex;
            justify-content: space-between;
            font-size: 0.8rem;
            color: #cbd5e1;
            margin-bottom: 4px;
        }
        .progress-bar-bg {
            background-color: rgba(255,255,255,0.05);
            border-radius: 6px;
            height: 8px;
            width: 100%;
            overflow: hidden;
        }
        .progress-bar-fill {
            height: 100%;
            border-radius: 6px;
            background: linear-gradient(90deg, #6366f1, #a855f7);
        }
        .insight-highlight {
            padding: 10px 14px;
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 10px;
            margin-bottom: 10px;
            font-size: 0.85rem;
            color: #cbd5e1;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="best-hero"><h1>✨ Student Result Analytics</h1><p>Experience state-of-the-art interactive result intelligence and insights</p></div>', unsafe_allow_html=True)

    # 1. Row 1: Premium KPIs
    summary = analyzer.get_result_summary()
    total_students = summary.get('total_students', 0)
    pass_pct = summary.get('pass_percentage', 0.0)
    avg_sgpa = summary.get('average_sgpa', 0.0)
    top_students = analyzer.get_top_students(1)
    top_sgpa = top_students[0]['SGPA'] if top_students else 0.0

    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    with kpi_col1:
        st.markdown(f"""
        <div class="metric-box" style="border-radius: 20px; border-color: rgba(99, 102, 241, 0.3); background: rgba(99, 102, 241, 0.04);">
            <div class="metric-icon" style="background: rgba(99, 102, 241, 0.2); color: #818cf8;"><i class="fas fa-users"></i></div>
            <div class="metric-label">Total Enrollment</div>
            <div class="metric-value">{total_students}</div>
        </div>
        """, unsafe_allow_html=True)
    with kpi_col2:
        st.markdown(f"""
        <div class="metric-box" style="border-radius: 20px; border-color: rgba(34, 197, 94, 0.3); background: rgba(34, 197, 94, 0.04);">
            <div class="metric-icon" style="background: rgba(34, 197, 94, 0.2); color: #22c55e;"><i class="fas fa-check-circle"></i></div>
            <div class="metric-label">Pass Percentage</div>
            <div class="metric-value">{pass_pct}%</div>
        </div>
        """, unsafe_allow_html=True)
    with kpi_col3:
        st.markdown(f"""
        <div class="metric-box" style="border-radius: 20px; border-color: rgba(251, 191, 36, 0.3); background: rgba(251, 191, 36, 0.04);">
            <div class="metric-icon" style="background: rgba(251, 191, 36, 0.2); color: #fbbf24;"><i class="fas fa-chart-line"></i></div>
            <div class="metric-label">Class Average</div>
            <div class="metric-value">{avg_sgpa}</div>
        </div>
        """, unsafe_allow_html=True)
    with kpi_col4:
        st.markdown(f"""
        <div class="metric-box" style="border-radius: 20px; border-color: rgba(168, 85, 247, 0.3); background: rgba(168, 85, 247, 0.04);">
            <div class="metric-icon" style="background: rgba(168, 85, 247, 0.2); color: #c084fc;"><i class="fas fa-crown"></i></div>
            <div class="metric-label">Top SGPA</div>
            <div class="metric-value">{top_sgpa}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 2. Row 2: Interactive Podium & Smart Insights
    r2_col1, r2_col2 = st.columns([6, 4])

    with r2_col1:
        st.markdown('<div class="best-card">', unsafe_allow_html=True)
        st.markdown('<div class="best-card-title"><i class="fas fa-trophy"></i> Academic Podium Leaders</div>', unsafe_allow_html=True)
        
        top_3 = analyzer.get_top_students(3)
        if len(top_3) >= 3:
            s1, s2, s3 = top_3[0], top_3[1], top_3[2]
            st.markdown(f"""
            <div class="podium-container">
                <div class="podium-step podium-2">
                    <div class="podium-badge badge-2">2</div>
                    <div class="podium-name" title="{s2.get('Name')}">{s2.get('Name')}</div>
                    <div class="podium-val">{s2.get('SGPA')}</div>
                </div>
                <div class="podium-step podium-1">
                    <div class="podium-badge badge-1">1</div>
                    <div class="podium-name" title="{s1.get('Name')}">{s1.get('Name')}</div>
                    <div class="podium-val">{s1.get('SGPA')}</div>
                </div>
                <div class="podium-step podium-3">
                    <div class="podium-badge badge-3">3</div>
                    <div class="podium-name" title="{s3.get('Name')}">{s3.get('Name')}</div>
                    <div class="podium-val">{s3.get('SGPA')}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        elif len(top_3) > 0:
            for idx, stud in enumerate(top_3, 1):
                st.markdown(f"🏆 Rank {idx}: **{stud.get('Name')}** (SGPA: {stud.get('SGPA')})")
        else:
            st.info("No leaderboard data.")
        st.markdown('</div>', unsafe_allow_html=True)

    with r2_col2:
        st.markdown('<div class="best-card">', unsafe_allow_html=True)
        st.markdown('<div class="best-card-title"><i class="fas fa-brain"></i> Intelligent Highlights</div>', unsafe_allow_html=True)
        
        insights = []
        if total_students > 0:
            insights.append(f"🟢 **Robust Success:** **{pass_pct}%** of students cleared this examination successfully.")
            
            subject_summary = analyzer.get_subject_grade_summary()
            if subject_summary:
                toughest = max(subject_summary, key=lambda x: x.get('Failure Rate (%)', 0))
                if toughest.get('Failure Rate (%)', 0) > 0:
                    insights.append(f"⚠️ **Toughest Subject:** `{toughest.get('Course Name')}` had the highest failure rate of **{toughest.get('Failure Rate (%)')}%**.")
                
                easiest = min(subject_summary, key=lambda x: x.get('Failure Rate (%)', 100))
                insights.append(f"🌟 **Strong Performance:** `{easiest.get('Course Name')}` saw outstanding outcomes with a **{100 - easiest.get('Failure Rate (%)'):.1f}%** pass rate.")
                
            if avg_sgpa >= 8.5:
                insights.append("🔥 **Excellent Batch:** The class average SGPA is exceptional, showcasing highly capable students.")
            elif avg_sgpa >= 7.0:
                insights.append("📈 **Healthy Average:** The cohort exhibits standard college performance curves.")
            else:
                insights.append("📉 **Underperforming:** Average score is below 7.0. Recommend extra tutoring sessions.")

        for ins in insights:
            st.markdown(f'<div class="insight-highlight">{ins}</div>', unsafe_allow_html=True)
            
        st.markdown('</div>', unsafe_allow_html=True)

    # 3. Row 3: Subject Performance Grid
    st.markdown('<div class="best-card">', unsafe_allow_html=True)
    st.markdown('<div class="best-card-title"><i class="fas fa-book-open"></i> Curriculum Performance Radar</div>', unsafe_allow_html=True)
    
    subject_summary = analyzer.get_subject_grade_summary()
    if subject_summary:
        for sub in subject_summary[:6]:
            course_name = sub.get('Course Name', 'Unknown')
            fail_rate = sub.get('Failure Rate (%)', 0)
            pass_rate = round(100 - fail_rate, 1)
            
            st.markdown(f"""
            <div class="progress-bar-container">
                <div class="progress-bar-label">
                    <span>{course_name}</span>
                    <strong>{pass_rate}% Pass Rate</strong>
                </div>
                <div class="progress-bar-bg">
                    <div class="progress-bar-fill" style="width: {pass_rate}%;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No subject data to display.")
    st.markdown('</div>', unsafe_allow_html=True)