import time 
import asyncio
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service


async def weather(user_text):
    driver = None
    try:
        options = webdriver.ChromeOptions()
        # options.add_argument('--headless')
        service = Service(executable_path=ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.get('https://www.gismeteo.ru/')
        weather_field = driver.find_element('xpath', "//input[@type = 'text']")
        weather_field.send_keys(user_text)
        await asyncio.sleep(2)
        link_element=driver.find_element(By.CSS_SELECTOR, 'a.city-link')
        link=link_element.get_attribute('href')
        print(link)
        driver.get(link)
        await asyncio.sleep(2) 
        # screensh=driver.find_element('xpath', "//section[@class='section section-content'][2]")
        screensh=driver.find_element('xpath', "//*[@class = 'content-column'][1]")
        path = f'{datetime.now().strftime("res/img/%H:%M:%S")}.png'.replace(':','_')
        screensh.screenshot(path)
        driver.quit()
        return path
    except:
        if driver: 
            driver.quit()

    
    

