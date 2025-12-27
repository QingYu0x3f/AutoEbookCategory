from test import AutoEbookCategory

# 创建实例
ebook_manager = AutoEbookCategory()

# 测试帮助信息
print("AutoEbookCategory测试程序")
print("=" * 30)
print("功能测试：")
print("1. 打开不存在的文件")
print("2. 打开非epub文件")
print("3. 模拟打开有效epub文件")
print("=" * 30)

# 测试1：打开不存在的文件
print("\n测试1：打开不存在的文件")
result = ebook_manager.open_epub("not_exists.epub")
print(f"结果：{'成功' if result else '失败'} (预期：失败)")

# 测试2：打开非epub文件
print("\n测试2：打开非epub文件")
result = ebook_manager.open_epub("readme.md")
print(f"结果：{'成功' if result else '失败'} (预期：失败)")

# 测试3：模拟打开有效epub文件
print("\n测试3：模拟打开有效epub文件")
print("注意：请确保当前目录下有有效的epub文件用于测试")
print("例如：将example.epub放置在当前目录下")

# 提示用户输入实际的epub文件路径进行测试
actual_epub_path = input("\n请输入实际的epub文件路径（留空跳过）：").strip()
if actual_epub_path:
    print(f"\n测试实际epub文件：{actual_epub_path}")
    if ebook_manager.open_epub(actual_epub_path):
        print("\n测试提取文本...")
        text = ebook_manager.extract_text()
        if text:
            print(f"成功提取文本，共 {len(text)} 个字符")
            print("前200个字符预览：")
            print(text[:200] + "...")
            
            print("\n测试保存为txt文件...")
            if ebook_manager.save_as_txt():
                print("文本保存成功！")
            else:
                print("文本保存失败！")
        else:
            print("提取文本失败！")
    else:
        print("打开epub文件失败！")

print("\n测试完成！")