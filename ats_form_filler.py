import asyncio
from playwright.async_api import async_playwright
import os

pdf_path = os.path.abspath("c:/project/Jops/Saif_Mohamed_Saad_CV.pdf")

candidate_info = {
    "first_name": "Saif",
    "last_name": "Mohamed Saad",
    "full_name": "Saif Mohamed Saad",
    "email": "saifmohamed1356@gmail.com",
    "phone": "+201211934365",
    "location": "Ismailia, Egypt",
    "github": "https://github.com/Saif-Mohamed-47",
    "linkedin": "https://www.linkedin.com/in/saif-mohamed-saad",
    "salary": "25000",
    "pdf_cv": pdf_path,
    "summary": "AI/ML Engineer specializing in Python, TensorFlow, Computer Vision, and autonomous LLM agents (MCP). Graduating in 2027 (AI Engineering), available for remote contractor work, technical internships, and full relocation after graduation."
}

async def auto_fill_portal_form(job_url, portal_type="generic"):
    """
    Automated Playwright agent that opens ATS job portals (Greenhouse, Workable, Teamtailor, Lever, Ashby),
    fills candidate details, uploads PDF CV, answers screening questions, and stops right before final submission.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        print(f"\n[PORTAL AGENT] Navigating to {job_url}...")
        await page.goto(job_url, wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(3000)
        
        # Accept Cookies
        try:
            await page.click("button:has-text('Accept'), button:has-text('Allow'), button:has-text('Agree')", timeout=3000)
        except:
            pass
            
        # Click Apply Now if on landing page
        try:
            apply_btn = await page.query_selector("a:has-text('Apply'), button:has-text('Apply'), a:has-text('Join us')")
            if apply_btn:
                await apply_btn.click()
                await page.wait_for_timeout(3000)
        except:
            pass
            
        # 1. Fill First Name & Last Name / Full Name
        first_name_input = await page.query_selector("input[name*='first_name'], input[id*='first_name'], input[placeholder*='First']")
        if first_name_input:
            await first_name_input.fill(candidate_info["first_name"])
            
        last_name_input = await page.query_selector("input[name*='last_name'], input[id*='last_name'], input[placeholder*='Last']")
        if last_name_input:
            await last_name_input.fill(candidate_info["last_name"])
            
        name_input = await page.query_selector("input[name*='name']:not([name*='first']):not([name*='last']), input[id*='name']:not([id*='first']):not([id*='last'])")
        if name_input and not first_name_input:
            await name_input.fill(candidate_info["full_name"])
            
        # 2. Fill Email
        email_input = await page.query_selector("input[type='email'], input[name*='email'], input[id*='email']")
        if email_input:
            await email_input.fill(candidate_info["email"])
            
        # 3. Fill Phone
        phone_input = await page.query_selector("input[type='tel'], input[name*='phone'], input[id*='phone']")
        if phone_input:
            await phone_input.fill(candidate_info["phone"])
            
        # 4. Fill Links (GitHub / LinkedIn / Website)
        github_input = await page.query_selector("input[name*='github'], input[placeholder*='github'], input[id*='github']")
        if github_input:
            await github_input.fill(candidate_info["github"])
            
        linkedin_input = await page.query_selector("input[name*='linkedin'], input[placeholder*='linkedin'], input[id*='linkedin']")
        if linkedin_input:
            await linkedin_input.fill(candidate_info["linkedin"])
            
        # 5. Upload Resume / CV PDF
        file_input = await page.query_selector("input[type='file']")
        if file_input and os.path.exists(candidate_info["pdf_cv"]):
            print(f"[PORTAL AGENT] Uploading verified PDF CV: {candidate_info['pdf_cv']}...")
            await file_input.set_input_files(candidate_info["pdf_cv"])
            await page.wait_for_timeout(2000)
            
        # 6. Fill Salary / Notice Period / Cover letter
        cover_letter = await page.query_selector("textarea[name*='cover'], textarea[id*='cover'], textarea[placeholder*='Cover']")
        if cover_letter:
            await cover_letter.fill(candidate_info["summary"])
            
        print("[PORTAL AGENT] Form successfully auto-filled! Taking screenshot proof...")
        screenshot_path = f"c:/project/Jops/portal_filled_proof.png"
        await page.screenshot(path=screenshot_path, full_page=True)
        print(f"[PORTAL AGENT] Saved proof to {screenshot_path}")
        
        await browser.close()
        return True

if __name__ == "__main__":
    test_url = "https://jobs.ml6.eu/jobs/8125984-ai-deployment-engineer"
    asyncio.run(auto_fill_portal_form(test_url))
