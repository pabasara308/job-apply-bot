"""
LinkedIn Easy Apply Bot - Ravidu Pabasara
==========================================
Remote Cybersecurity Jobs වලට automatically apply කරනවා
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

# ==================== SETUP ====================
def setup_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-popup-blocking")
    # options.add_argument("--headless")  # Background එකේ run කරන්න uncomment කරන්න
    
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    return driver

def random_sleep(min_sec=1, max_sec=3):
    """Human-like delay"""
    time.sleep(random.uniform(min_sec, max_sec))

# ==================== LOGIN ====================
def linkedin_login(driver):
    print("🔐 LinkedIn Login කරනවා...")
    driver.get("https://www.linkedin.com/login")
    random_sleep(3, 5)
    
    try:
        # Try multiple selectors for email field
        email_field = None
        for selector in [
            (By.ID, "username"),
            (By.NAME, "session_key"),
            (By.XPATH, "//input[@type='email']"),
            (By.XPATH, "//input[contains(@autocomplete,'email')]"),
        ]:
            try:
                email_field = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located(selector)
                )
                break
            except:
                continue

        if email_field:
            email_field.clear()
            email_field.send_keys(LINKEDIN_EMAIL)
            random_sleep()

            password_field = None
            for selector in [
                (By.ID, "password"),
                (By.NAME, "session_password"),
                (By.XPATH, "//input[@type='password']"),
            ]:
                try:
                    password_field = driver.find_element(*selector)
                    break
                except:
                    continue

            if password_field:
                password_field.clear()
                password_field.send_keys(LINKEDIN_PASSWORD)
                random_sleep()
                password_field.send_keys(Keys.RETURN)
                random_sleep(4, 6)

                if "feed" in driver.current_url or "mynetwork" in driver.current_url:
                    print("✅ Login සාර්ථකයි!")
                    return True

        # Manual login fallback
        print("\n⚠️  Auto login වුනේ නෑ.")
        print("👉 Browser එකේ manually LinkedIn login කරන්න")
        print("✅ Login වෙලා ඉවර වුනාම Enter press කරන්න...")
        input()
        print("✅ Manual login සාර්ථකයි!")
        return True

    except Exception as e:
        print(f"\n⚠️  Browser එකේ manually LinkedIn login කරන්න")
        print("✅ Login වෙලා Enter press කරන්න...")
        input()
        return True

# ==================== SEARCH JOBS ====================
def search_jobs(driver, keyword):
    print(f"\n🔍 Searching: {keyword} (Remote)...")
    
    search_url = (
        f"https://www.linkedin.com/jobs/search/?"
        f"keywords={keyword.replace(' ', '%20')}"
        f"&location=Worldwide"
        f"&f_AL=true"
        f"&f_WT=2"
        f"&sortBy=DD"
        f"&geoId=92000000"  # Worldwide geoId
    )
    
    driver.get(search_url)
    random_sleep(3, 5)

# ==================== APPLY TO JOB ====================
def fill_application_form(driver):
    """Multi-step application form fill කරනවා"""
    
    max_steps = 8  # Maximum form steps
    
    for step in range(max_steps):
        random_sleep(1, 2)
        
        # Common form fields fill කරනවා
        try:
            # Phone number fields
            phone_fields = driver.find_elements(
                By.XPATH, "//input[contains(@id,'phoneNumber') or contains(@name,'phone')]"
            )
            for field in phone_fields:
                if field.is_displayed() and not field.get_attribute("value"):
                    field.clear()
                    field.send_keys(PHONE)
            
            # Text inputs (years of experience, etc.)
            text_inputs = driver.find_elements(
                By.XPATH, "//input[@type='text' and not(@value)]"
            )
            for inp in text_inputs:
                if inp.is_displayed():
                    label = ""
                    try:
                        label_id = inp.get_attribute("id")
                        label_elem = driver.find_element(
                            By.XPATH, f"//label[@for='{label_id}']"
                        )
                        label = label_elem.text.lower()
                    except:
                        pass
                    
                    if "year" in label or "experience" in label:
                        if not inp.get_attribute("value"):
                            inp.send_keys(EXPERIENCE_YEARS)
                    elif "city" in label or "location" in label:
                        if not inp.get_attribute("value"):
                            inp.send_keys(LOCATION)
            
            # Radio buttons (Yes/No questions - default Yes)
            radio_buttons = driver.find_elements(
                By.XPATH, "//input[@type='radio']"
            )
            for radio in radio_buttons:
                try:
                    if radio.is_displayed() and not radio.is_selected():
                        label_for = radio.get_attribute("id")
                        label_text = ""
                        try:
                            label_elem = driver.find_element(
                                By.XPATH, f"//label[@for='{label_for}']"
                            )
                            label_text = label_elem.text.lower()
                        except:
                            pass
                        
                        if "yes" in label_text:
                            radio.click()
                            random_sleep(0.5, 1)
                except:
                    pass
            
            # Dropdowns
            selects = driver.find_elements(By.TAG_NAME, "select")
            for select in selects:
                try:
                    from selenium.webdriver.support.ui import Select
                    if select.is_displayed():
                        sel = Select(select)
                        options = sel.options
                        if len(options) > 1:
                            sel.select_by_index(1)  # First option select කරනවා
                except:
                    pass
                    
        except Exception as e:
            pass
        
        # Next / Submit button click කරනවා
        try:
            # "Next" button
            next_btn = driver.find_elements(
                By.XPATH, 
                "//button[contains(@aria-label,'Continue') or contains(@aria-label,'Next') or contains(text(),'Next')]"
            )
            if next_btn:
                next_btn[0].click()
                random_sleep(1, 2)
                continue
            
            # "Review" button  
            review_btn = driver.find_elements(
                By.XPATH,
                "//button[contains(@aria-label,'Review') or contains(text(),'Review')]"
            )
            if review_btn:
                review_btn[0].click()
                random_sleep(1, 2)
                continue
            
            # "Submit" button - Final step
            submit_btn = driver.find_elements(
                By.XPATH,
                "//button[contains(@aria-label,'Submit application') or contains(text(),'Submit')]"
            )
            if submit_btn:
                submit_btn[0].click()
                random_sleep(2, 3)
                print("    ✅ Application submitted!")
                
                # Close confirmation dialog
                try:
                    close_btn = driver.find_element(
                        By.XPATH, "//button[@aria-label='Dismiss']"
                    )
                    close_btn.click()
                except:
                    pass
                return True
                
        except Exception as e:
            pass
    
    return False

def apply_to_jobs(driver, keyword, applied_count, max_applications):
    """Job listings scan කරලා apply කරනවා"""
    
    search_jobs(driver, keyword)
    applications_this_session = 0
    
    while applied_count < max_applications:
        try:
            wait = WebDriverWait(driver, 15)
            job_cards = None
            
            selectors = [
                (By.XPATH, "//li[contains(@class,'jobs-search-results__list-item')]"),
                (By.XPATH, "//li[contains(@class,'scaffold-layout__list-item')]"),
                (By.CSS_SELECTOR, "[data-occludable-job-id]"),
                (By.XPATH, "//li[@data-occludable-entity-urn]"),
                (By.XPATH, "//div[contains(@data-view-name,'job-card')]"),
            ]
            
            for sel in selectors:
                try:
                    cards = WebDriverWait(driver, 5).until(EC.presence_of_all_elements_located(sel))
                    if cards:
                        job_cards = cards
                        break
                except:
                    continue
            
            if not job_cards:
                print("  ⏱️  Timeout - No jobs loaded")
                break
            
            print(f"  📋 {len(job_cards)} jobs found")
            
            for i, card in enumerate(job_cards):
                if applied_count >= max_applications:
                    break
                    
                try:
                    # Job title from card itself first
                    job_title = f"Job #{i+1}"
                    try:
                        for ts in [
                            ".//a[contains(@class,'job-card-list__title')]",
                            ".//span[contains(@class,'job-card-list__title')]",
                            ".//strong",
                            ".//a[@href]",
                        ]:
                            el = card.find_element(By.XPATH, ts)
                            if el.text.strip():
                                job_title = el.text.strip()
                                break
                    except:
                        pass

                    # Job card click කරනවා
                    try:
                        card.click()
                    except:
                        driver.execute_script("arguments[0].click();", card)
                    random_sleep(2, 3)
                    
                    # Easy Apply button check - wait for job detail to load
                    random_sleep(1, 2)
                    easy_apply_btn = None
                    
                    for ea_sel in [
                        "//button[contains(@aria-label,'Easy Apply')]",
                        "//button[.//li-icon[@type='linkedin-bug']]",
                        "//button[contains(@class,'jobs-apply-button') and not(contains(@aria-label,'no longer'))]",
                        "//div[contains(@class,'jobs-s-apply')]//button",
                        "//button[contains(text(),'Easy Apply')]",
                    ]:
                        try:
                            btns = driver.find_elements(By.XPATH, ea_sel)
                            visible = [b for b in btns if b.is_displayed() and b.is_enabled()]
                            if visible:
                                # Make sure it says Easy Apply not just Apply
                                for b in visible:
                                    label = b.get_attribute("aria-label") or b.text or ""
                                    if "easy" in label.lower() or "Easy" in label:
                                        easy_apply_btn = b
                                        break
                                if easy_apply_btn:
                                    break
                        except:
                            continue
                    
                    if not easy_apply_btn:
                        print(f"  ⏭️  Skipped (No Easy Apply): {job_title[:50]}")
                        continue
                    
                    print(f"\n  📝 Applying: {job_title[:60]}...")
                    try:
                        driver.execute_script("arguments[0].scrollIntoView(true);", easy_apply_btn)
                        random_sleep(0.5, 1)
                        easy_apply_btn.click()
                    except:
                        driver.execute_script("arguments[0].click();", easy_apply_btn)
                    random_sleep(2, 3)
                    
                    # Application form fill කරනවා
                    success = fill_application_form(driver)
                    
                    if success:
                        applied_count += 1
                        applications_this_session += 1
                        print(f"  ✅ Applied! Total: {applied_count}/{max_applications}")
                    else:
                        # Close modal if application failed
                        try:
                            close = driver.find_element(
                                By.XPATH, "//button[@aria-label='Dismiss']"
                            )
                            close.click()
                            random_sleep()
                            
                            # Confirm discard
                            discard = driver.find_element(
                                By.XPATH, "//button[contains(text(),'Discard')]"
                            )
                            discard.click()
                        except:
                            pass
                        print(f"  ⚠️  Manual review needed: {job_title[:50]}")
                    
                    # Human-like delay between applications
                    random_sleep(3, 7)
                    
                except ElementClickInterceptedException:
                    random_sleep(2)
                    continue
                except Exception as e:
                    continue
            
            # Next page
            try:
                next_page = driver.find_element(
                    By.XPATH, "//button[@aria-label='View next page']"
                )
                next_page.click()
                random_sleep(3, 5)
            except:
                print("  📄 No more pages")
                break
                
        except TimeoutException:
            print("  ⏱️  Timeout - No jobs loaded")
            break
        except Exception as e:
            print(f"  ❌ Error: {e}")
            break
    
    return applied_count

# ==================== MAIN ====================
def main():
    print("=" * 50)
    print("🤖 LinkedIn Job Application Bot")
    print(f"👤 Applying as: {NAME}")
    print(f"🎯 Target: {MAX_APPLICATIONS_PER_DAY} applications")
    print("=" * 50)
    
    driver = setup_driver()
    applied_count = 0
    
    try:
        # Login
        if not linkedin_login(driver):
            print("Login failed. Stopping.")
            return
        
        # Each keyword වලට apply කරනවා
        for keyword in JOB_KEYWORDS:
            if applied_count >= MAX_APPLICATIONS_PER_DAY:
                print(f"\n🎉 Daily limit reached! {applied_count} applications sent!")
                break
            
            print(f"\n{'='*40}")
            print(f"🔍 Keyword: {keyword}")
            print(f"{'='*40}")
            
            applied_count = apply_to_jobs(
                driver, keyword, applied_count, MAX_APPLICATIONS_PER_DAY
            )
            
            random_sleep(5, 10)  # Keyword change delay
        
        print(f"\n{'='*50}")
        print(f"✅ Done! Total applications sent: {applied_count}")
        print(f"{'='*50}")
        
    except KeyboardInterrupt:
        print(f"\n⛔ Stopped by user. Applications sent: {applied_count}")
    finally:
        input("\nEnter press කරන්න close වෙනවා...")
        driver.quit()

if __name__ == "__main__":
    main()
