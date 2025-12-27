from test import AutoEbookCategory
import os
import json

# 创建实例
manager = AutoEbookCategory()

print("电子书目录扫描测试程序")
print("=" * 60)
print("此程序用于测试电子书目录扫描功能，包括系列统计、字数统计等")
print("支持功能：")
print("1. 识别epub子目录结构")
print("2. 跳过大小超过130MB的漫画文件")
print("3. 计算每个系列的总字数")
print("4. 检测并跳过图片数量超过50张的漫画文件")
print("5. 支持将统计结果导出为Excel表格")
print("=" * 60)

while True:
    print("\n测试选项：")
    print("1. 测试不存在的目录")
    print("2. 测试非目录路径")
    print("3. 测试真实的电子书目录")
    print("4. 测试Excel导出功能")
    print("0. 退出")
    
    choice = input("请选择测试选项 (0-4): ")
    
    if choice == '0':
        print("程序已退出")
        break
    
    elif choice == '1':
        print("\n测试不存在的目录...")
        non_existent_dir = "C:/this/directory/does/not/exist"
        results = manager.scan_ebook_directory(non_existent_dir)
        print(f"扫描结果数量: {len(results)}")
    
    elif choice == '2':
        print("\n测试非目录路径...")
        # 使用当前脚本作为非目录路径示例
        non_dir_path = os.path.abspath(__file__)
        results = manager.scan_ebook_directory(non_dir_path)
        print(f"扫描结果数量: {len(results)}")
    
    elif choice == '3':
        print("\n测试真实的电子书目录")
        dir_path = input("请输入电子书目录路径: ")
        
        # 提示是否以JSON格式输出结果
        json_output = input("是否以JSON格式输出结果? (y/n): ").lower() == 'y'
        
        print("开始扫描目录...")
        results = manager.scan_ebook_directory(dir_path)
        
        if results:
            if json_output:
                # 输出JSON格式结果
                print("\nJSON格式结果:")
                print(json.dumps(results, ensure_ascii=False, indent=2))
            else:
                # 打印格式化的结果
                manager.print_scan_results(results)
            
            # 提示是否导出Excel（如果有结果且库可用）
            if hasattr(manager, 'export_to_excel'):
                if hasattr(manager, 'EXCEL_AVAILABLE') and manager.EXCEL_AVAILABLE:
                    export_excel = input("是否将扫描结果导出为Excel文件？(y/n): ").lower() == 'y'
                    if export_excel:
                        manager.export_to_excel(results)
                else:
                    print("提示：Excel导出功能不可用，请安装openpyxl库。")
        else:
            print("未找到任何电子书文件或扫描失败")
    
    elif choice == '4':
        print("\n测试Excel导出功能")
        
        if hasattr(manager, 'export_to_excel'):
            if hasattr(manager, 'EXCEL_AVAILABLE') and manager.EXCEL_AVAILABLE:
                dir_path = input("请输入电子书目录路径: ")
                print("开始扫描目录...")
                results = manager.scan_ebook_directory(dir_path)
                
                if results:
                    print("扫描完成，准备导出Excel...")
                    success = manager.export_to_excel(results)
                    if success:
                        print("Excel导出测试成功")
                    else:
                        print("Excel导出测试失败")
                else:
                    print("没有扫描结果可导出")
            else:
                print("错误：Excel导出功能不可用，需要安装openpyxl库。")
                print("请运行以下命令安装依赖：")
                print("pip install openpyxl")
        else:
            print("错误：AutoEbookCategory类中未找到export_to_excel方法")
    
    else:
        print("无效的选择，请重新输入")

print("\n测试完成")