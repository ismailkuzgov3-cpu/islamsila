import requests
from bs4 import BeautifulSoup
import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import os


def scrape_books(pages=5):
    base_url = "http://books.toscrape.com/"
    current_url = base_url
    all_books = []
    
    for page_num in range(1, pages + 1):
        print(f"Парсинг страницы {page_num}: {current_url}")
        
        
        response = requests.get(current_url)
        soup = BeautifulSoup(response.content, 'html.parser')
        
       
        books = soup.find_all('article', class_='product_pod')
        
        for book in books:
            
            title_element = book.find('h3').find('a')
            title = title_element.get('title', '').strip()
            
           
            price_element = book.find('p', class_='price_color')
            price = price_element.text.strip() if price_element else 'N/A'
            
            
            availability_element = book.find('p', class_='instock availability')
            availability = availability_element.text.strip() if availability_element else 'N/A'
            
            
            book_link = title_element.get('href', '')
            if book_link and not book_link.startswith('http'):
                book_link = base_url + 'catalogue/' + book_link.replace('../', '')
            
            book_data = {
                'title': title,
                'price': price,
                'availability': availability,
                'url': book_link
            }
            
            all_books.append(book_data)
        
        
        next_button = soup.find('li', class_='next')
        if next_button:
            next_link = next_button.find('a').get('href')
            if 'catalogue/' not in next_link:
                next_link = 'catalogue/' + next_link
            current_url = base_url + next_link
        else:
            break
    
    
    with open('books_data.json', 'w', encoding='utf-8') as f:
        json.dump(all_books, f, ensure_ascii=False, indent=2)
    
    print(f"Сохранено {len(all_books)} книг в файл books_data.json")
    return all_books


def find_and_screenshot_thirst(books_data):
    
    thirst_book = None
    for book in books_data:
        if 'thirst' in book['title'].lower():
            thirst_book = book
            break
    
    if not thirst_book:
        print("Книга 'Thirst' не найдена в распарсенных данных")
        return
    
    print(f"Найдена книга 'Thirst': {thirst_book['title']}")
    print(f"URL: {thirst_book['url']}")
    
 
    chrome_options = Options()
    chrome_options.add_argument('--headless')  
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    
   
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        
        driver.get(thirst_book['url'])
        time.sleep(2)  
        
       
        screenshot_path = 'thirst_book_screenshot.png'
        driver.save_screenshot(screenshot_path)
        print(f"Скриншот сохранен как: {screenshot_path}")
        
    finally:
        driver.quit()


def main():
    
    books_data = scrape_books(pages=5)
    
    
    find_and_screenshot_thirst(books_data)

if __name__ == "__main__":
    main()