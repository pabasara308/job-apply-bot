"""
Indeed Job Application Bot - Ravidu Pabasara
=============================================
Indeed remote cybersecurity jobs වලට automatically apply කරනවා
"""

import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import (
    NoSuchElementException, TimeoutException,
    ElementClickInterceptedException
)
from config import *

def setup_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

def random_sleep(min_sec=1, max_sec=3):
    time.sleep(random.uniform(min_sec, max_sec))

def indeed_login(driver):
    print("🔐 Indeed Login කරනවා...")
    driver.get("https://secure.indeed.com/auth")
    random_sleep(3, 4)
    
    try:
        email_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "ifl-InputFormField-3"))
        )
        email_field.send_keys(INDEED_EMAIL)
        random_sleep()
        
        continue_btn = driver.find_element(
            By.XPATH, "//button[@type='submit']"
        )
        continue_btn.click()
        random_sleep(3, 5)
        
        # Password
        try:
            pwd_field = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "ifl-InputFormField-121"))
            )
            pwd_field.send_keys(INDEED_PASSWORD)
            random_sleep()
            
            sign_in_btn = driver.find_element(By.XPATH, "//button[@type='submit']")
            sign_in_btn.click()
            random_sleep(3, 5)
        except:
            print("⚠️  Password step - manual intervention needed")
            input("Password enter කරලා login වෙලා Enter press කරන්න...")
        
        print("✅ Indeed Login සාර්ථකයි!")
        return True
        
    except Exception as e:
        print(f"❌ Login error: {e}")
        print("Manual login කරන්න...")
        input("Browser එකේ login කරලා Enter press කරන්න...")
        return True

def search_indeed_jobs(driver, keyword):
    print(f"\n🔍 Indeed Search: {keyword} (Remote)...")
    
    search_url = (
        f"https://www.indeed.com/jobs?"
        f"q={keyword.replace(' ', '+')}"
        f"&l=Remote"
        f"&sc=0kf%3Aattr(DSQF7)%3B"  # Remote filter
        f"&sort=date"
    )
    
    driver.get(search_url)
    random_sleep(3, 5)

def apply_indeed_job(driver, job_url, job_title):
    """Single Indeed job apply කරනවා"""
    
    driver.get(job_url)
    random_sleep(2, 3)
    
    try:
        # "Apply now" button
        apply_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//button[contains(@class,'ia-IndeedApplyButton') or contains(text(),'Apply now') or contains(text(),'Easily apply')]"
            ))
        )
        apply_btn.click()
        random_sleep(2, 3)
        
        # New tab handle කරනවා
        if len(driver.window_handles) > 1:
            driver.switch_to.window(driver.window_handles[-1])
            random_sleep(2, 3)
        
        # Multi-step form fill කරනවා
        for step in range(6):
            random_sleep(1, 2)
            
            # Name fields
            name_fields = driver.find_elements(
                By.XPATH, "//input[contains(@name,'name') or contains(@id,'name')]"
            )
            for field in name_fields:
                if field.is_displayed() and not field.get_attribute("value"):
                    if "first" in (field.get_attribute("name") or "").lower():
                        field.send_keys("Ravidu")
                    elif "last" in (field.get_attribute("name") or "").lower():
                        field.send_keys("Pabasara")
                    else:
                        field.send_keys(NAME)
            
            # Email fields
            email_fields = driver.find_elements(
                By.XPATH, "//input[@type='email' or contains(@name,'email')]"
            )
            for field in email_fields:
                if field.is_displayed() and not field.get_attribute("value"):
                    field.send_keys(EMAIL)
            
            # Phone fields
            phone_fields = driver.find_elements(
                By.XPATH, "//input[@type='tel' or contains(@name,'phone')]"
            )
            for field in phone_fields:
                if field.is_displayed() and not field.get_attribute("value"):
                    field.send_keys(PHONE)
            
            # Resume/CV upload
            file_inputs = driver.find_elements(
                By.XPATH, "//input[@type='file']"
            )
            for inp in file_inputs:
                try:
                    import os
                    cv_full_path = os.path.abspath(CV_PATH)
                    if os.path.exists(cv_full_path):
                        inp.send_keys(cv_full_path)
                        random_sleep(2, 3)
                except:
                    pass
            
            # Cover letter textarea
            textareas = driver.find_elements(By.TAG_NAME, "textarea")
            for ta in textareas:
                if ta.is_displayed() and not ta.get_attribute("value"):
                    ta.send_keys(COVER_LETTER[:500])  # First 500 chars
            
            # Continue/Next/Submit buttons
            try:
                submit_btns = driver.find_elements(
                    By.XPATH,
                    "//button[@type='submit' or contains(text(),'Continue') or contains(text(),'Next') or contains(text(),'Submit')]"
                )
                
                for btn in submit_btns:
                    if btn.is_displayed() and btn.is_enabled():
                        btn_text = btn.text.lower()
                        if "submit" in btn_text or "apply" in btn_text:
                            btn.click()
                            random_sleep(2, 3)
                            print(f"    ✅ Submitted: {job_title[:50]}")
                            
                            # Close new tab
                            if len(driver.window_handles) > 1:
                                driver.close()
                                driver.switch_to.window(driver.window_handles[0])
                            return True
                        elif "continue" in btn_text or "next" in btn_text:
                            btn.click()
                            random_sleep(1, 2)
                            break
            except:
                pass
        
        # Close tab if not submitted
        if len(driver.window_handles) > 1:
            driver.close()
            driver.switch_to.window(driver.window_handles[0])
            
        return False
        
    except TimeoutException:
        print(f"    ⏭️  No direct apply button: {job_title[:50]}")
        return False
    except Exception as e:
        if len(driver.window_handles) > 1:
            driver.close()
            driver.switch_to.window(driver.window_handles[0])
        return False

def scrape_and_apply(driver, keyword, applied_count, max_applications):
    """Indeed jobs scrape කරලා apply කරනවා"""
    
    search_indeed_jobs(driver, keyword)
    
    page = 0
    while applied_count < max_applications:
        try:
            wait = WebDriverWait(driver, 10)
            job_cards = wait.until(
                EC.presence_of_all_elements_located(
                    (By.XPATH, "//div[contains(@class,'job_seen_beacon') or contains(@class,'tapItem')]")
                )
            )
            
            print(f"  📋 {len(job_cards)} jobs found on page {page + 1}")
            
            job_links = []
            for card in job_cards:
                try:
                    link = card.find_element(By.XPATH, ".//a[contains(@class,'jcs-JobTitle')]")
                    job_links.append({
                        'url': link.get_attribute('href'),
                        'title': link.text
                    })
                except:
                    pass
            
            for job in job_links:
                if applied_count >= max_applications:
                    break
                
                if not job['url']:
                    continue
                
                print(f"\n  📝 Trying: {job['title'][:60]}...")
                success = apply_indeed_job(driver, job['url'], job['title'])
                
                if success:
                    applied_count += 1
                    print(f"  ✅ Applied! Total: {applied_count}/{max_applications}")
                
                random_sleep(3, 7)
                
                # Back to search results
                driver.back()
                random_sleep(2, 3)
            
            # Next page
            try:
                next_btn = driver.find_element(
                    By.XPATH, "//a[@aria-label='Next Page' or contains(@data-testid,'pagination-page-next')]"
                )
                next_btn.click()
                page += 1
                random_sleep(3, 5)
            except:
                print("  📄 No more pages")
                break
                
        except TimeoutException:
            print("  ⏱️  No jobs loaded")
            break
        except Exception as e:
            print(f"  ❌ Error: {e}")
            break
    
    return applied_count

def main():
    print("=" * 50)
    print("🤖 Indeed Job Application Bot")
    print(f"👤 Applying as: {NAME}")
    print(f"🎯 Target: {MAX_APPLICATIONS_PER_DAY} applications")
    print("=" * 50)
    
    driver = setup_driver()
    applied_count = 0
    
    try:
        indeed_login(driver)
        
        for keyword in JOB_KEYWORDS:
            if applied_count >= MAX_APPLICATIONS_PER_DAY:
                print(f"\n🎉 Daily limit reached! {applied_count} applications sent!")
                break
            
            print(f"\n{'='*40}")
            print(f"🔍 Keyword: {keyword}")
            print(f"{'='*40}")
            
            applied_count = scrape_and_apply(
                driver, keyword, applied_count, MAX_APPLICATIONS_PER_DAY
            )
            
            random_sleep(5, 10)
        
        print(f"\n{'='*50}")
        print(f"✅ Done! Total applications sent: {applied_count}")
        print(f"{'='*50}")
        
    except KeyboardInterrupt:
        print(f"\n⛔ Stopped. Applications sent: {applied_count}")
    finally:
        input("\nEnter press කරන්න close වෙනවා...")
        driver.quit()

if __name__ == "__main__":
    main()
