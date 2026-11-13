"""Mở cửa sổ demo GA trên desktop (tương đương lệnh: python -m optipass.gui)."""

# Lấy hàm main của giao diện trong gói optipass.
from optipass.gui import main

# Chỉ mở cửa sổ khi chạy trực tiếp file này, không mở khi file bị import.
if __name__ == "__main__":
    # Mở cửa sổ demo GA.
    main()
