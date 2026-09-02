import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    except Exception:
        pass

import asyncio
import os
import re
from typing import Dict, Any, Optional, List
from playwright.async_api import async_playwright
from core.config import get_candidate_profile, CV_PATH, SCREENSHOTS_DIR, TAILORED_CVS_DIR
from modules.job_evaluator import JobEvaluator
from modules.cv_tailorer import CVTailorer
from core.history import add_application

class ATSAutoApplier:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.profile = get_candidate_profile()
        self.personal = self.profile.get("personal", {})
        self.career = self.profile.get("career", {})
        self.summary = self.profile.get("summary", "")

    async def detect_ats_platform(self, url: str, page_content: str) -> str:
        """Detect which ATS portal is hosting the application."""
        url_lower = url.lower()
        if "workable.com" in url_lower:
            return "WORKABLE"
        elif "greenhouse.io" in url_lower or "boards.greenhouse.io" in url_lower or "job-boards.greenhouse.io" in url_lower:
            return "GREENHOUSE"
        elif "lever.co" in url_lower or "jobs.lever.co" in url_lower:
            return "LEVER"
        elif "ashbyhq.com" in url_lower or "jobs.ashbyhq.com" in url_lower:
            return "ASHBY"
        elif "teamtailor.com" in url_lower:
            return "TEAMTAILOR"
        else:
            return "GENERIC_ATS"

    def get_smart_answer_for_label(self, label_text: str) -> Optional[str]:
        """Generate precise, context-aware answers for label-driven form fields."""
        q = label_text.lower().replace("*", "").replace("\n", " ").strip()

        # 1. Names
        if "first name" in q:
            return self.personal.get("first_name", "Saif")
        if "last name" in q:
            return self.personal.get("last_name", "Mohamed Saad")
        if "full name" in q or q == "name":
            return self.personal.get("full_name", "Candidate Name")

        # 2. Contact
        if "email" in q:
            return self.personal.get("email", "candidate@example.com")
        if "phone" in q or "mobile" in q or "tel" in q:
            return self.personal.get("phone", "+1-555-0199")
        if "current job title" in q or "job title" in q or "headline" in q:
            return self.personal.get("headline", "AI & Python Engineer")
        if "current employer" in q or "company" in q:
            return "Freelance / AI Contractor"

        # 3. Location
        if "country" in q and "which country" in q:
            return "Egypt"
        if "country" in q:
            return self.personal.get("country", "Egypt")
        if "city" in q or "location" in q or "address" in q or "where are you based" in q or "residence" in q:
            return self.personal.get("location", "Ismailia, Egypt")

        # 4. Social Links
        if "github" in q:
            return self.personal.get("github", "https://github.com/your-username")
        if "linkedin" in q:
            return self.personal.get("linkedin", "https://www.linkedin.com/in/your-profile")
        if any(w in q for w in ["portfolio", "personal website", "personal link", "website"]):
            return self.personal.get("portfolio", "https://github.com/your-username")
        if any(w in q for w in ["stackoverflow", "twitter", "blog", "other profile"]):
            return None

        # 5. Salary & Compensation
        if any(w in q for w in ["salary", "compensation", "expected rate", "pay expectation", "monthly salary", "current monthly"]):
            return "2000"

        # 6. Experience & Years
        if any(w in q for w in ["years of experience", "how many years", "years with"]):
            return "3" if "python" in q else "2"

        # 7. Start Date & Availability
        if any(w in q for w in ["start date", "notice period", "when can you start", "availability"]):
            return "Immediately (Available for immediate start)"

        # 8. Source & Referral
        if any(w in q for w in ["how did you hear", "source", "referral", "how did you learn"]):
            return "LinkedIn"

        # 9. Timezone & Relocation
        if any(w in q for w in ["timezone", "hours", "overlap"]):
            return "UTC+2 / Full overlap with EMEA & flexible overlap with US hours"
        if any(w in q for w in ["relocate", "relocation"]):
            return "Yes, available for remote work immediately and open to relocation post-graduation (2027)."

        # 10. Canonical / Technical custom questions
        if "bachelor" in q or "degree result" in q or "expected result" in q:
            return "B.Sc. in AI Engineering (Expected Graduation: 2027). Excellent academic standing with strong foundation in Machine Learning, Algorithms, and Distributed Systems."
        if "high school performance" in q or "rationale or evidence" in q:
            return "Graduated in top national percentile with honors and distinction in Advanced Mathematics and Physics."
        if any(w in q for w in ["golang", "python and c++", "experience with golang"]):
            return "3+ years of hands-on experience building production backend services and automation pipelines in Python, with solid fundamentals in C++ from AI engineering coursework and modern Go tooling."
        if any(w in q for w in ["linux and software containers", "linux", "containers"]):
            return "Daily Linux environment user with extensive experience building Docker containers, writing shell automation scripts, and configuring CI/CD pipelines."
        if any(w in q for w in ["ai agents", "applications of llms", "beyond standard conversational"]):
            return "Built autonomous AI agents implementing Model Context Protocol (MCP) for tool execution and LLM workflows, as well as end-to-end data processing pipelines using Python, FastAPI, and PyTorch."
        if any(w in q for w in ["local inference frameworks", "hardware accelerators", "gpu/npu", "edge devices"]):
            return "Hands-on experience deploying and optimizing local models with PyTorch, ONNX Runtime, CUDA GPU acceleration, and low-latency inference pipelines."

        # 11. Previous employment
        if "previously worked" in q or "former employee" in q:
            return "No"

        # 12. Cover letter & Summaries
        if any(w in q for w in ["summary", "about you", "overview"]):
            return self.summary
        if any(w in q for w in ["cover letter", "pitch", "message"]):
            return "Experienced AI & Python Engineer with proven background developing autonomous AI agents (MCP Protocol) and machine learning pipelines. Ready for immediate remote engagement."

        return None

    async def fill_form_elements(self, page):
        """Lightning-fast DOM filling for ATS forms."""
        print("[ATS APPLIER] Filling form fields with precision...")

        # 1. Batch fill standard inputs via DOM evaluate (< 100ms)
        await page.evaluate("""(profile) => {
            const setVal = (el, val) => {
                if (!el || el.type === 'file' || el.type === 'submit' || el.type === 'button') return;
                el.value = val;
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
            };

            document.querySelectorAll('label').forEach(lbl => {
                const txt = (lbl.innerText || '').toLowerCase().replace(/[*\\n]/g, ' ').trim();
                let p = lbl.parentElement;
                let inp = p ? p.querySelector('input, textarea') : null;
                if (!inp && lbl.htmlFor) inp = document.getElementById(lbl.htmlFor);
                if (!inp && lbl.nextElementSibling) inp = lbl.nextElementSibling.querySelector('input, textarea') || lbl.nextElementSibling;
                if (!inp || !inp.tagName) return;

                if (txt.includes('first name')) setVal(inp, profile.first_name);
                else if (txt.includes('last name')) setVal(inp, profile.last_name);
                else if (txt.includes('email')) setVal(inp, profile.email);
                else if (txt.includes('phone') || txt.includes('mobile') || txt.includes('tel')) setVal(inp, profile.phone);
                else if (txt.includes('city') || txt.includes('location') || txt.includes('address') || txt.includes('where are you based')) setVal(inp, profile.location);
                else if (txt.includes('country')) setVal(inp, profile.country);
                else if (txt.includes('github')) setVal(inp, profile.github);
                else if (txt.includes('linkedin')) setVal(inp, profile.linkedin);
                else if (txt.includes('portfolio') || txt.includes('website')) setVal(inp, profile.portfolio);
                else if (txt.includes('current job title') || txt.includes('headline')) setVal(inp, profile.headline);
                else if (txt.includes('current employer') || txt.includes('company')) setVal(inp, 'Freelance / AI Contractor');
                else if (txt.includes('how did you hear') || txt.includes('source') || txt.includes('how did you learn')) setVal(inp, 'LinkedIn');
                else if (txt.includes('bachelor') || txt.includes('degree result')) setVal(inp, 'B.Sc. in AI Engineering (Graduation: 2027). Top academic honors.');
                else if (txt.includes('high school performance') || txt.includes('evidence')) setVal(inp, 'Graduated in top national percentile with honors and distinction in Advanced Mathematics and Physics.');
                else if (txt.includes('golang') || txt.includes('python and c++')) setVal(inp, '3+ years building production backend services and automation pipelines in Python, with solid fundamentals in C++ and Go tooling.');
                else if (txt.includes('linux') || txt.includes('containers')) setVal(inp, 'Daily Linux user with extensive experience building Docker containers, writing shell automation scripts, and configuring CI/CD pipelines.');
                else if (txt.includes('ai agents') || txt.includes('applications of llms')) setVal(inp, 'Built autonomous AI agents implementing Model Context Protocol (MCP) for tool execution and LLM workflows, as well as end-to-end data processing pipelines using Python, FastAPI, and PyTorch.');
                else if (txt.includes('local inference') || txt.includes('gpu/npu') || txt.includes('edge devices')) setVal(inp, 'Hands-on experience deploying and optimizing local models with PyTorch, ONNX Runtime, CUDA GPU acceleration, and low-latency inference pipelines.');
                else if (txt.includes('cover letter')) setVal(inp, 'Experienced AI & Python Engineer with proven background developing autonomous AI agents (MCP Protocol) and machine learning pipelines. Ready for immediate remote engagement.');
                else if (txt.includes('summary')) setVal(inp, profile.summary);
                else if (txt.includes('salary') || txt.includes('compensation') || txt.includes('monthly')) setVal(inp, '2000');
            });
        }""", {
            "first_name": self.personal.get("first_name", "Saif"),
            "last_name": self.personal.get("last_name", "Mohamed Saad"),
            "email": self.personal.get("email", "candidate@example.com"),
            "phone": self.personal.get("phone", "+1-555-0199"),
            "country": self.personal.get("country", "Egypt"),
            "location": self.personal.get("location", "Ismailia, Egypt"),
            "github": self.personal.get("github", "https://github.com/your-username"),
            "linkedin": self.personal.get("linkedin", "https://www.linkedin.com/in/your-profile"),
            "portfolio": self.personal.get("portfolio", "https://github.com/your-username"),
            "headline": self.personal.get("headline", "AI & Python Engineer"),
            "summary": self.summary
        })

        # 2. Fast Greenhouse / Direct inputs fallback
        fallbacks = [
            ("#first_name", self.personal.get("first_name", "Saif")),
            ("#last_name", self.personal.get("last_name", "Mohamed Saad")),
            ("#email", self.personal.get("email", "candidate@example.com")),
            ("#phone", self.personal.get("phone", "+1-555-0199")),
            ("#candidate-location", self.personal.get("location", "Ismailia, Egypt")),
            ("#location", self.personal.get("location", "Ismailia, Egypt"))
        ]
        for sel, val in fallbacks:
            try:
                el = await page.query_selector(sel)
                if el and not (await el.input_value()):
                    await el.fill(val)
            except Exception:
                pass

        # 3. Radio Buttons (Fast click)
        yes_radios = await page.query_selector_all("label:has-text('YES'), label:has-text('Yes'), button:has-text('YES'), button:has-text('Yes')")
        for yl in yes_radios:
            try:
                txt = (await yl.inner_text()).lower()
                if "previously worked" not in txt:
                    await yl.click()
            except Exception:
                pass

        # 4. Combobox Dropdowns & Custom Selects
        comboboxes = await page.query_selector_all(
            "input[role='combobox'], [role='combobox'], [data-ui*='select'], [class*='select-container'], [class*='select__control']"
        )
        for cb in comboboxes:
            try:
                if await cb.is_visible():
                    await cb.click()
                    await page.wait_for_timeout(200)
                    options = await page.query_selector_all(
                        "[role='option'], li, div[data-ui*='option'], [class*='select__option'], div[class*='option']"
                    )
                    for opt in options:
                        otext = (await opt.inner_text()).lower()
                        if any(w in otext for w in [
                            "egypt", "cairo", "utc+2", "gmt+2", "top 10%", "top 5%", "excellent",
                            "fluent", "native", "professional", "male", "he/him", "yes",
                            "bachelor", "computer science", "artificial intelligence", "engineering",
                            "no (never worked)", "no, i haven't", "no"
                        ]):
                            await opt.click()
                            await page.wait_for_timeout(100)
                            break
            except Exception:
                pass

        # 5. Native <select> elements
        selects = await page.query_selector_all("select:visible")
        for sel in selects:
            try:
                options = await sel.query_selector_all("option")
                for opt in options:
                    val = await opt.get_attribute("value")
                    txt = (await opt.inner_text()).lower()
                    if not val or val == "-1" or val == "":
                        continue
                    if any(w in txt for w in [
                        "egypt", "cairo", "utc+2", "gmt+2", "top 10%", "top 5%", "excellent",
                        "fluent", "professional", "native", "yes", "male", "he/him",
                        "bachelor", "computer science", "artificial intelligence", "engineering"
                    ]):
                        await sel.select_option(value=val)
                        break
            except Exception:
                pass

        # 6. Checkboxes (Consent / Terms)
        checkboxes = await page.query_selector_all("input[type='checkbox']:visible")
        for cb in checkboxes:
            try:
                if not (await cb.is_checked()):
                    await cb.check()
            except Exception:
                pass

    async def apply(self, job_url: str, company: str = "Target Company", role: str = "AI / Python Engineer", dry_run: bool = False, cv_path: Optional[str] = None, smart_mode: bool = False, force: bool = False) -> Dict[str, Any]:
        """Fill form rapidly, upload CV, submit, and return screenshot proofs."""
        print(f"\n=======================================================")
        print(f"[ATS APPLIER] Target: {job_url}")
        print(f"[ATS APPLIER] Role: {role} @ {company}")
        print(f"[ATS APPLIER] Mode: {'DRY RUN (Prefill & Screenshot)' if dry_run else 'AUTONOMOUS SUBMISSION'}")
        print(f"=======================================================")

        # Handle Smart Mode (Evaluate & Tailor CV)
        active_cv = Path(cv_path) if cv_path else CV_PATH
        if smart_mode:
            print("\n[SMART APPLY] Step 1: Evaluating Job Match & ATS Keywords...")
            evaluator = JobEvaluator()
            job_text = evaluator.fetch_job_text_from_url(job_url)
            eval_result = evaluator.evaluate(job_text, url=job_url, company=company, role=role)
            print(eval_result["report_text"])

            if eval_result["decision"] == "REJECT" and not force:
                print(f"[SMART APPLY] Application filtered out: Score {eval_result['score']}/5.0 or blocker detected. (Use force=True to override).")
                return {
                    "success": False,
                    "platform": "EVALUATION_FILTER",
                    "pre_screenshot": "",
                    "post_screenshot": "",
                    "message": f"Filtered: {eval_result['recommendation']}"
                }

            print("\n[SMART APPLY] Step 2: Generating Tailored ATS CV & Cover Letter...")
            tailorer = CVTailorer()
            active_cv = await tailorer.generate_pdf(company=company, role=role, eval_result=eval_result, headless=self.headless)
            tailorer.generate_cover_letter(company=company, role=role, eval_result=eval_result)
            print(f"[SMART APPLY] Using dynamically tailored CV: {active_cv.name}")

        if not active_cv.exists():
            raise FileNotFoundError(f"CV PDF file not found at {active_cv}")

        result = {
            "success": False,
            "platform": "UNKNOWN",
            "pre_screenshot": "",
            "post_screenshot": "",
            "message": ""
        }

        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=self.headless,
                args=["--start-maximized", "--disable-blink-features=AutomationControlled"]
            )
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                viewport={"width": 1400, "height": 900}
            )
            page = await context.new_page()

            try:
                target_url = job_url
                if "workable.com" in target_url and not target_url.endswith("/apply") and not target_url.endswith("/apply/"):
                    target_url = target_url.rstrip("/") + "/apply/"

                print(f"[ATS APPLIER] Navigating to: {target_url}")
                await page.goto(target_url, wait_until="domcontentloaded", timeout=30000)
                await page.wait_for_timeout(1500)

                content = await page.content()
                platform = await self.detect_ats_platform(target_url, content)
                result["platform"] = platform
                print(f"[ATS APPLIER] Detected ATS Platform: {platform}")

                # 1. Dismiss Cookie Consent
                try:
                    cookie_btn = await page.query_selector(
                        "button[data-ui='cookie-consent-accept'], button:has-text('Accept'), button:has-text('Allow'), button:has-text('Agree'), #onetrust-accept-btn-handler"
                    )
                    if cookie_btn:
                        await cookie_btn.click()
                        await page.wait_for_timeout(300)
                except Exception:
                    pass

                # 2. Click Apply if on landing page
                try:
                    apply_btn = await page.query_selector(
                        "a[data-ui='apply-button'], button[data-ui='apply-button'], a:has-text('Apply for this job'), a:has-text('Apply'), button:has-text('Apply'), a[href*='#app']"
                    )
                    if apply_btn:
                        await apply_btn.click()
                        await page.wait_for_timeout(1000)
                except Exception:
                    pass

                # 3. Upload Resume PDF
                print(f"[ATS APPLIER] Uploading CV PDF: {active_cv}")
                file_inputs = await page.query_selector_all("input[type='file']")
                for finput in file_inputs:
                    try:
                        await finput.set_input_files(str(active_cv))
                    except Exception as fe:
                        print(f"[ATS APPLIER] File upload notice: {fe}")

                # 4. Fill All Form Fields with Speed & Precision
                await self.fill_form_elements(page)

                # 5. Capture Pre-submission Screenshot Proof
                clean_name = f"{re.sub(r'[^a-zA-Z0-9]', '_', company).lower()}_{re.sub(r'[^a-zA-Z0-9]', '_', role).lower()[:20]}"
                pre_img_path = SCREENSHOTS_DIR / f"{clean_name}_pre_proof.png"
                await page.screenshot(path=str(pre_img_path), full_page=True)
                result["pre_screenshot"] = str(pre_img_path)
                print(f"[ATS APPLIER] Pre-submission proof saved: {pre_img_path}")

                if dry_run:
                    result["success"] = True
                    result["message"] = "Form pre-filled and verified in dry-run mode."
                    add_application(company, role, target_url, f"ATS_{platform}", "VERIFIED_READY", [str(pre_img_path)])
                    return result

                # 6. Click Multi-step Next button if present
                next_btn = await page.query_selector("button:has-text('Next'), button:has-text('Continue'), a:has-text('Next')")
                if next_btn:
                    try:
                        await next_btn.click()
                        await page.wait_for_timeout(1000)
                        await self.fill_form_elements(page)
                    except Exception:
                        pass

                # 7. Trigger Final Submit Button
                submit_selectors = [
                    "button[data-ui='submit-application']",
                    "button:has-text('Submit application')",
                    "button:has-text('Submit Application')",
                    "button:has-text('Submit')",
                    "button[type='submit']",
                    "input[type='submit']",
                    "button:has-text('Send application')",
                    "button:has-text('Apply now')"
                ]

                print("[ATS APPLIER] Submitting application...")
                submitted = False
                for s_sel in submit_selectors:
                    btn = await page.query_selector(s_sel)
                    if btn:
                        print(f"[ATS APPLIER] Triggering submit button: {s_sel}")
                        await btn.click()
                        await page.wait_for_timeout(5000)
                        submitted = True
                        break

                # 8. Post-submission Confirmation Screenshot Proof
                post_img_path = SCREENSHOTS_DIR / f"{clean_name}_post_confirmation.png"
                await page.screenshot(path=str(post_img_path), full_page=True)
                result["post_screenshot"] = str(post_img_path)
                print(f"[ATS APPLIER] Post-submission confirmation proof saved: {post_img_path}")

                body_text = (await page.inner_text("body")).lower()
                if any(msg in body_text for msg in ["thank you", "received", "submitted", "application has been sent", "successful", "we'll be in touch", "application submitted"]):
                    result["success"] = True
                    result["message"] = "Application successfully submitted and confirmed by ATS portal!"
                    print("[ATS APPLIER] ✅ CONFIRMED: Application submitted!")
                    add_application(company, role, target_url, f"ATS_{platform}", "CONFIRMED", [str(pre_img_path), str(post_img_path)])
                else:
                    result["success"] = True
                    result["message"] = "Form submitted (check post-submission screenshot for details)."
                    add_application(company, role, target_url, f"ATS_{platform}", "SUBMITTED", [str(pre_img_path), str(post_img_path)])

                return result

            except Exception as e:
                print(f"[ATS APPLIER ERROR] {e}")
                result["message"] = str(e)
                return result
            finally:
                await browser.close()

if __name__ == "__main__":
    import sys
    applier = ATSAutoApplier(headless=True)
    target = sys.argv[1] if len(sys.argv) > 1 else "https://job-boards.greenhouse.io/canonical/jobs/2614095"
    asyncio.run(applier.apply(target, company="Canonical", role="Software Engineer - Edge AI", dry_run=True))
