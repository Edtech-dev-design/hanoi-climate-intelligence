# -*- coding: utf-8 -*-
"""
VNU Hanoi Climate Intelligence System - Preflight Subsystem Checks
This script performs a diagnostic run of all Python modules, compiled C++ components,
data registries, and environmental connections before starting the web server.
"""

import sys
import os
import json
import socket
import subprocess
import time

# Colored output formatting for Windows Console
def print_success(msg):
    print(f"\033[92m[✓] {msg}\033[0m")

def print_warning(msg):
    print(f"\033[93m[!] {msg}\033[0m")

def print_error(msg):
    print(f"\033[91m[✗] {msg}\033[0m")

def print_header(msg):
    print(f"\n\033[96m==================================================\n{msg}\n==================================================\033[0m")

def kill_port_owner(port):
    """Checks if a port is in use and terminates the occupying process."""
    try:
        # Runs netstat to check if port is listening
        cmd = f"netstat -ano | findstr LISTENING | findstr :{port}"
        output = subprocess.check_output(cmd, shell=True).decode("utf-8", errors="ignore")
        pids = set()
        for line in output.strip().split("\n"):
            parts = line.strip().split()
            if len(parts) >= 5:
                pids.add(parts[-1])
        
        if pids:
            print_warning(f"Cổng {port} đang bị chiếm giữ bởi các tiến trình PIDs: {', '.join(pids)}.")
            for pid in pids:
                print(f"Đang chấm dứt tiến trình PID {pid} để nhường chỗ...")
                subprocess.run(f"taskkill /F /PID {pid}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1)
            return True
    except subprocess.CalledProcessError:
        # netstat returns non-zero exit code if no matches found (port is free)
        pass
    except Exception as e:
        print_warning(f"Không thể kiểm tra/giải phóng cổng {port}: {e}")
    return False

def main():
    # Enable ANSI escape sequences on Windows 10/11 CMD
    os.system("")
    
    print_header("HANOI CLIMATE INTELLIGENCE - HỆ THỐNG KIỂM SOÁT KHỞI CHẠY")
    
    errors = 0
    warnings = 0
    
    # 1. Check Python Environment
    print("\n[1/5] Kiểm tra môi trường Python...")
    print(f"   - Python Executable: {sys.executable}")
    print(f"   - Python Version: {sys.version.split()[0]}")
    if sys.version_info < (3, 8):
        print_error("Python version must be >= 3.8")
        errors += 1
    else:
        print_success("Phiên bản Python đạt yêu cầu (>= 3.8).")
        
    # 2. Check Package Dependencies
    print("\n[2/5] Kiểm tra các thư viện bắt buộc (requirements.txt)...")
    required_packages = ["fastapi", "uvicorn", "pandas", "numpy", "sklearn", "requests"]
    for pkg in required_packages:
        try:
            __import__(pkg)
            print_success(f"Thư viện '{pkg}' đã được cài đặt và nhập thành công.")
        except ImportError:
            print_error(f"Thiếu thư viện '{pkg}'. Vui lòng chạy pip install -r requirements.txt")
            errors += 1
            
    # 3. Check Hanoi AI Registries & Local Data
    print("\n[3/5] Thử nghiệm cấu trúc dữ liệu vùng (ZoneRegistry)...")
    try:
        from hanoi_ai import ZoneRegistry
        registry = ZoneRegistry()
        zones = registry.zones
        districts = registry.districts
        print_success(f"Đã nạp thành công '{registry.path.name}'.")
        print_success(f"Tìm thấy {len(zones)} vùng con quy hoạch và {len(districts)} quận/huyện.")
        
        # Verify specific district baselines
        if "Đống Đa" in districts:
            print_success("Đã tìm thấy thông số cơ sở quận Đống Đa.")
        else:
            print_warning("Không tìm thấy thông số cơ sở của Đống Đa trong zones.json.")
            warnings += 1
    except Exception as e:
        print_error(f"Lỗi khi kiểm tra dữ liệu hanoi_ai/data: {e}")
        errors += 1
        
    # 4. Check C++ Optimizer Solver Loading & Execution
    print("\n[4/5] Kiểm tra động cơ tối ưu hóa C++ Hybrid...")
    try:
        # Register dll paths for MSYS2 on Windows
        if hasattr(os, "add_dll_directory"):
            msys_path = r"C:\msys64\ucrt64\bin"
            if os.path.exists(msys_path):
                try:
                    os.add_dll_directory(msys_path)
                except Exception:
                    pass
            try:
                os.add_dll_directory(os.getcwd())
            except Exception:
                pass

        from hanoi_ai.optimizer import HanoiClimateOptimizer
        optimizer = HanoiClimateOptimizer()
        
        if optimizer.cpp_available:
            print_success("Module biên dịch C++ 'hanoi_climate_opt_cpp.pyd' nạp thành công.")
            # Run simple test execution
            pm25, uhi = optimizer.predict_metrics(20.0, 60.0, 10000.0, 50.0, 3.0)
            print_success(f"C++ solver test run: PM2.5 = {pm25:.1f} | UHI = {uhi:.2f}°C (Tốc độ cao)")
        else:
            print_warning("Module C++ chưa biên dịch hoặc bị lỗi liên kết. Ứng dụng sẽ chạy chế độ Fallback bằng Python.")
            warnings += 1
    except Exception as e:
        print_warning(f"Động cơ C++ phát sinh cảnh báo: {e}. Đã cấu hình chạy chế độ dự phòng Python.")
        warnings += 1
        
    # 5. Check API Connectivity & Global Telemetry
    print("\n[5/5] Kiểm tra các kết nối mạng khí hậu quốc tế (WMO, Copernicus, Landsat)...")
    try:
        from hanoi_ai.global_connectors import HanoiGlobalConnectors
        connectors = HanoiGlobalConnectors()
        
        # Test integrated telemetry (offline degradation test)
        telemetry = connectors.get_integrated_environmental_index("Đống Đa")
        print_success("Hệ thống kết nối thời tiết đã khởi tạo thành công.")
        print_success(f"Landsat LST Anomaly: {telemetry['landsat_telemetry']['surface_temperature_anomaly_celsius']:.2f}°C")
        print_success(f"Copernicus Aerosol Index: {telemetry['copernicus_telemetry']['aerosol_index']:.2f}")
        print_success(f"WMO Rain Forecast: {telemetry['wmo_telemetry']['rainfall_forecast_24h_mm']:.1f} mm")
    except Exception as e:
        print_warning(f"Lỗi khi kiểm tra kết nối API thời tiết quốc tế: {e}. Hệ thống sẽ chạy offline-first với dữ liệu giả lập.")
        warnings += 1

    # 6. Check Port Availability (8501)
    print_header("KIỂM TRA CỔNG MẠNG 8501")
    kill_port_owner(8501)
    
    # Check if port is free now
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", 8501))
        print_success("Cổng 8501 hoàn toàn trống. Sẵn sàng khởi động máy chủ.")
        s.close()
    except socket.error:
        print_error("Cổng 8501 vẫn đang bị chiếm dụng bởi tiến trình khác không thể dọn dẹp!")
        errors += 1
        
    print_header("TỔNG HỢP KIỂM TRA TRƯỚC KHỞI CHẠY (PREFLIGHT BRIEF)")
    print(f"   - Số lỗi nghiêm trọng (Errors): {errors}")
    print(f"   - Số cảnh báo hệ thống (Warnings): {warnings}")
    
    if errors > 0:
        print_error("HỆ THỐNG KHÔNG ĐẠT TIÊU CHUẨN AN TOÀN ĐỂ KHỞI CHẠY!")
        sys.exit(1)
    else:
        print_success("HỆ THỐNG ĐÃ ĐẠT TIÊU CHUẨN AN TOÀN ĐỂ KHỞI CHẠY CÓ KIỂM SOÁT.")
        sys.exit(0)

if __name__ == "__main__":
    main()
