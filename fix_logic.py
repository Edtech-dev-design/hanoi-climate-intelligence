import re

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Fix Chat logic
chat_search = r'# Ô nhập câu hỏi mới\s*user_q = st\.text_input\("Nhập câu hỏi của bạn tại đây:", value=q_click if q_click else "", placeholder="Ví dụ: Đề xuất phương án phủ xanh mái nhà ở quận Hoàng Mai\.\.\."\)\s*if st\.button\("Gửi câu hỏi", type="secondary"\) and user_q\.strip\(\) \!= "":\s*# Thêm tin nhắn của user vào lịch sử\s*st\.session_state\.chat_history\.append\(\{"role": "user", "content": user_q\}\)\s*with st\.spinner\("Chuyên gia AI đang phân tích dữ liệu và soạn câu trả lời\.\.\."\):'
chat_replace = """# Ô nhập câu hỏi mới
        user_q = st.chat_input("Nhập câu hỏi của bạn tại đây (Nhấn Enter để gửi)...")
        
        if q_click:
            user_q = q_click
            
        if user_q and user_q.strip() != "":
            # Thêm tin nhắn của user vào lịch sử
            st.session_state.chat_history.append({"role": "user", "content": user_q})
            st.markdown(f'<div class="chat-message chat-user"><div class="chat-meta">Cư dân / Nhà quy hoạch</div><div>{user_q}</div></div>', unsafe_allow_html=True)
            
            with st.spinner("Chuyên gia AI đang phân tích dữ liệu và soạn câu trả lời..."):"""

content = re.sub(chat_search, chat_replace, content, flags=re.DOTALL)

# 2. Fix Report button nesting bug
report_bug_search = r'st\.session_state\.last_generated_report = report_content\s*st\.success\("Đã tạo báo cáo khoa học thành công!"\)\s*# Hiển thị báo cáo dưới dạng Markdown\s*st\.markdown\(\'<div class="glass-card">\', unsafe_allow_html=True\)\s*st\.markdown\(report_content\)\s*st\.markdown\(\'</div>\', unsafe_allow_html=True\)\s*# Nút tải báo cáo dạng text\s*st\.download_button\(\s*label="📥 Tải báo cáo xuống \(\.md\)",\s*data=report_content,\s*file_name=f"bao_cao_quy_hoach_\{sel_dist\}_\{datetime\.datetime\.now\(\)\.strftime\(\'%Y%m%d\'\)\}\.md",\s*mime="text/plain"\s*\)'
report_bug_replace = """st.session_state.last_generated_report = report_content
                    st.success("Đã tạo báo cáo khoa học thành công!")
                
                # Lưu vào session state và rerun để tránh lỗi lồng button
                st.rerun()"""

content = re.sub(report_bug_search, report_bug_replace, content, flags=re.DOTALL)

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Patch applied!")
