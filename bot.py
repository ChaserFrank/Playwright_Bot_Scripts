"""
Playwright Bot Script

This script automates web browsing using Playwright to mimic human-like behavior. It visits a list
of URLs, scrolls pages, clicks on links and ads, and handles pop-ups. It also uses proxies to
avoid detection. The bot is designed to simulate real user interactions for testing or data
collection purposes.

Features:
1. Human-like scrolling and clicking.
2. Random delays to mimic human behavior.
3. Proxy support for IP rotation.
4. Multi-threading for scalability.
5. Logging for activity tracking.

Usage:
1. Install dependencies: `pip install playwright faker`
2. Install Playwright browsers: `playwright install`
3. Run the script: `python playwright_bot.py`

"""

import time
import random
import logging
import threading
from faker import Faker
from playwright.sync_api import sync_playwright, Error  # Import Error only

# Initialize Faker for random data
fake = Faker()

# Set up logging
logging.basicConfig(
    filename="bot_activity.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# List of proxies (replace with your proxies)
PROXIES = [
    "http://proxy1:port",
    "http://proxy2:port",
    "http://proxy3:port",
]

def human_like_scroll(page):
    """
    Simulate human-like scrolling on a webpage.

    Args:
        page: The Playwright page object to interact with.
    """
    scroll_pause_time = random.uniform(0.5, 2)  # Random pause between scrolls
    scroll_amount = random.randint(200, 800)  # Random scroll amount

    for _ in range(random.randint(3, 6)):  # Scroll 3-6 times
        page.mouse.wheel(0, scroll_amount)
        time.sleep(scroll_pause_time)

def human_like_click(element):
    """
    Simulate human-like clicking on an element.

    Args:
        element: The element to click on.
    """
    # Move the mouse to the element and click
    element.scroll_into_view_if_needed()
    element.hover()
    time.sleep(random.uniform(0.5, 1.5))  # Random delay before clicking
    element.click()

def human_like_wait():
    """
    Simulate human-like waiting for a random duration.
    """
    time.sleep(random.uniform(10, 30))  # Wait for 10-30 seconds

def handle_popups(page):  # pylint: disable=unused-argument
    """
    Handle JavaScript pop-ups and alerts on the page.

    Args:
        page: The Playwright page object to interact with.
    """
    try:
        # Handle JavaScript alerts
        page.on(
            "dialog",
            lambda dialog: dialog.accept() if random.choice([True, False]) else dialog.dismiss()
        )
    except Error as e:
        logging.warning("Error handling pop-ups: %s", e)

def visit_page(url, proxy):
    """
    Visit a webpage and mimic human-like behavior.

    Args:
        url: The URL of the webpage to visit.
        proxy: The proxy server to use for the request.
    """
    try:
        with sync_playwright() as p:
            # Launch browser with proxy
            browser = p.chromium.launch(
                proxy={"server": proxy},
                headless=False  # Run in non-headless mode
            )
            context = browser.new_context(user_agent=fake.user_agent())  # Randomize user-agent
            page = context.new_page()

            # Navigate to the URL
            page.goto(url)
            logging.info("Visiting: %s using proxy: %s", url, proxy)

            # Handle pop-ups and alerts
            handle_popups(page)

            # Simulate scrolling
            human_like_scroll(page)

            # Find all clickable elements (links, buttons, and ads)
            clickable_elements = page.query_selector_all("a, button")
            ad_elements = page.query_selector_all(".ad-class")  # Replace with actual ad class

            # Randomly click on a few links/buttons
            if clickable_elements:
                for _ in range(random.randint(1, 3)):  # Click 1-3 elements
                    element = random.choice(clickable_elements)
                    try:
                        logging.info("Clicking on: %s", element.inner_text())
                        human_like_click(element)
                        handle_popups(page)  # Handle any pop-ups after clicking
                        human_like_wait()  # Wait after clicking
                        human_like_scroll(page)  # Scroll on the new page
                    except Error as e:
                        logging.error("Could not click element: %s", e)

            # Randomly click on ads (if any)
            if ad_elements:
                for _ in range(random.randint(1, 2)):  # Click 1-2 ads
                    ad = random.choice(ad_elements)
                    try:
                        logging.info("Clicking on ad: %s", ad.inner_text())
                        human_like_click(ad)
                        handle_popups(page)  # Handle any pop-ups after clicking
                        human_like_wait()  # Wait after clicking
                        human_like_scroll(page)  # Scroll on the new page
                    except Error as e:
                        logging.error("Could not click ad: %s", e)

            # Simulate waiting on the page
            human_like_wait()

            # Close the browser
            context.close()
            browser.close()

    except TimeoutError as e:  # Use built-in TimeoutError
        logging.error("Timeout while visiting %s: %s", url, e)
    except Error as e:  # Use Playwright's Error
        logging.error("An error occurred while visiting %s: %s", url, e)

def run_bot(urls, proxy):
    """
    Run the bot for a list of URLs using the specified proxy.

    Args:
        urls: A list of URLs to visit.
        proxy: The proxy server to use for the requests.
    """
    for url in urls:
        visit_page(url, proxy)

def chunk_list(lst, n):
    """
    Split a list into chunks of size `n`.

    Args:
        lst: The list to split.
        n: The size of each chunk.

    Yields:
        A chunk of the list.
    """
    for i in range(0, len(lst), n):
        yield lst[i:i + n]

# List of URLs to visit
URLS = [
    "https://your-website.com/page1",
    "https://your-website.com/page2",
    "https://your-website.com/page3",
]

# Number of threads (adjust based on your system's capabilities)
NUM_THREADS = 3
url_chunks = list(chunk_list(URLS, NUM_THREADS))

# Create and start threads
threads = []
for idx, chunk in enumerate(url_chunks):  # Renamed 'i' to 'idx' to avoid redefinition
    selected_proxy = PROXIES[idx % len(PROXIES)]  # Use 'idx' instead of 'i'
    thread = threading.Thread(target=run_bot, args=(chunk, selected_proxy))
    threads.append(thread)
    thread.start()

# Wait for all threads to complete
for thread in threads:
    thread.join()

logging.info("Bot execution completed.")
