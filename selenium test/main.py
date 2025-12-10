import time
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service


service = Service(executable_path=ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

driver.get('https://www.gismeteo.ru/')
time.sleep(3)
today_button = driver.find_element('xpath', "//a[@data-stat-value='today']")
today_button.click()
time.sleep(2)
# weather_field = driver.find_element('xpath', "//input[@type = 'text']")
# weather_field.send_keys("Черкесск")
screensh=driver.find_element('xpath', "//section[@class='section section-content'][2]")
screensh.screenshot('scr.png')


# driver.find_element('xpath', "//li[@class = 'group-city '][1]")

time.sleep(2)




# он открывает браузер идет на яндекс погоду
# делает скриншот
# и отправяет в телеграм
# по команде
# ты вводишь команду
# он идет делает скриншот погоды и отправляет в телеграм

