"""
# 一、从C语言网爬取所有的题库
import requests
from lxml import etree
import pandas as pd
import time

# 构建表格（字典）的格式
problem_infos = {}   #创建空表格（字典）
problem_infos["题目编号"] = []  # 设置“题目编号”这一列为空列表
problem_infos["题目标题"] = []  # 设置“题目标题”这一列为空列表
problem_infos["题目网址"] = []  # 设置“题目网址”这一列为空列表
problem_infos["题目难易度"] = []  # 设置“题目难易度”这一列为空列表
problem_infos["题目完成度"] = []  # 设置“题目完成度”这一列为空列表

# 1.构建基础网址
base_url = "https://www.dotcpp.com/oj/problemset.php?page="

# 2.按页对网页进行爬取、解析、提取和保存
num_pages = 97  # 97
for i in range(1, num_pages + 1):
    url = base_url + str(i)
    print(url)
    # 2.1爬取网页
    res = requests.get(url)
    # 2.2解析网页
    tree = etree.HTML(res.text)   # 将网页源代码转换为xml格式
    # 2.3从tree中提取相关信息
    # 找到所有的行节点
    node_rows = tree.xpath("//table[@class = 'problems-table']/tbody/tr")
    for node_row in node_rows:
        problem_id = node_row.xpath("./td[2]//text()")[0]   # 用xpath获得的是数组
        problem_title = node_row.xpath("./td[3]//text()")[0]  # @href表示获取href属性的值
        problem_url = "https://www.dotcpp.com" + node_row.xpath("./td[3]//a/@href")[0]
        try:
            problem_hardness = node_row.xpath("./td[4]//text()")[0]
        except:
            problem_hardness = ""
        problem_complete = node_row.xpath("./td[5]//text()")[0]

        # 将数据添加到表格（字典）
        problem_infos["题目编号"].append(problem_id)
        problem_infos["题目标题"].append(problem_title)
        problem_infos["题目网址"].append(problem_url)
        problem_infos["题目难易度"].append(problem_hardness)
        problem_infos["题目完成度"].append(problem_complete)

    # 2.4 采集一页保存一次(excel)
    data = pd.DataFrame(problem_infos)
    data.to_excel("C语言网题库.xlsx", index=False)
    time.sleep(1)
"""
import json
import os.path

"""
# 从图片网站爬取和下载图片
import requests
from lxml import etree
import time
import os   #常用于文件和文件的操作

# 1.构建基础网址
base_url = "https://www.pngall.com/category/animals/page/"

# 2.按页对动物分类的页面进行爬取、解析、提取和保存
num_pages = 37
for i in range(1, num_pages + 1):
    url = base_url + str(i)
    # 2.1对动物分类页面进行爬取
    res_classes = requests.get(url)
    # 2.2对采集的页面进行解析
    tree_classes = etree.HTML(res_classes.text)
    # 2.3对当前页面的所有分类进行提取
    node_classes = tree_classes.xpath("//div[@id='content-pages']/article")
    for node_class in node_classes:
        class_url = node_class.xpath(".//a//@href")[0]
        class_name = node_class.xpath(".//h3//text()")[0]
        class_name = class_name.strip()  # 将字符串前后所有的空格，回车，制表符全部去掉

        print(i, "/", num_pages, class_name, "......")
        # 2.3.1对当前分类页面进行爬取、解析和提取（第二层页面）
        res_images = requests.get(class_url)
        tree_images = etree.HTML(res_images.text)
        # 2.3.2提取所有图片链接
        url_images = tree_images.xpath("//div[@class='attachment-box']/a/img/@data-lazy-src")
        url_images = [url_image.replace("-thumb", "")for url_image in url_images]
        print(url_images)
        # 2.3.3下载图片并保存
        # 创建保存的文件夹
        class_path = "download/images/" + class_name
        if not os.path.exists(class_path):
            os.makedirs(class_path)
        # 保存图片
        for j, url_image in enumerate(url_images):
            res_image = requests.get(url_image)
            if res_image.status_code == 200:
                path_image = class_path + "/" + str(j) + ".png"
                # 将下载的图片保存到本地文件中
                with open(path_image, "wb") as f:
                    f.write(res_image.content)
            time.sleep(1)
"""

# 三、selenium的实现
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.by import By
import pandas as pd
import time

# 1、创建选项
options = Options()
# 禁用沙盒模式，因为在沙盒模式下，有些函数无法执行
options.add_argument("--no-sandbox")
# 代码执行完成后，不关闭浏览器
options.add_experimental_option("detach", True)
# 禁止检测自动化脚本：这是反爬虫的基础操作
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_argument("disable-blink-features=AutomationControlled")

# 2。创建服务：使用当前目录下的chromedriver.exe驱动创建服务
service = Service("chromedriver.exe")

# 3.创建浏览器对象、打开并最大化
browser = webdriver.Chrome(options=options, service=service)
browser.get("https://www.taobao.com")
browser.maximize_window()

# 4.保存登录的cookie和自动加载cookie
path_cookie = "taobao_cookie.json"
if not os.path.exists(path_cookie):
    time.sleep(60)
    dict_cookies = browser.get_cookies()
    s_cookies = json.dumps(dict_cookies)
    with open(path_cookie, "w") as f:
        f.write(s_cookies)
else:
    with open(path_cookie, 'r') as f:
        cookies = json.load(f)
        for cookie in cookies:
            browser.add_cookie(cookie)
    # 刷新浏览器
    browser.refresh()
    time.sleep(3)

# 5.使用关键词搜索商品、解析、提取信息
key_word = "笔记本电脑"
url = "https://s.taobao.com/search?q=" + key_word
browser.get(url)
time.sleep(3)
# 将滚动条划到最低端
browser.execute_script("window.scrollTo(0,document.documentElement.scrollHeight")
time.sleep(2)
# 5.1 创建等待对象
# 在查找节点是，如果搜索不到，会在20秒内持续搜索，直到搜索到；如果超过20秒没有搜索到，则触发异常
wait = WebDriverWait(browser, 20)

# 5.2 获取商品的总页数
element_num_pages = wait.until(
    EC.presence_of_element_located((By.XPATH, "//div[@class='next-pagination-list']/nutton[last()]")))
num_pages = int(element_num_pages.txt)
