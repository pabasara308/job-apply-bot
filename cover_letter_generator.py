"""
Cover Letter Generator - Claude AI Powered
==========================================
සෑම job එකකටම unique cover letter generate කරනවා
"""

import requests
import json
from config import *

ANTHROPIC_API_KEY = "YOUR_API_KEY_HERE"  # config.py එකේ දාන්න

def generate_cover_letter(job_title, company_name, job_description=""):
    """Claude AI use කරලා personalized cover letter generate කරනවා"""
    
    prompt = f"""Write a professional cover letter for the following job application.

Applicant Details:
- Name: {NAME}
- Email: {EMAIL}
- Phone: {PHONE}
- Location: {LOCATION}
- Experience: 4+ years in IT Security, Network Operations, Technical Support
- Current Study: BSc in Cyber Security & Network Administration, University of Skövde, Sweden
- Skills: Firewall management, SIEM tools, Penetration testing, Active Directory, Linux, Network Support (LAN/WAN/DNS/DHCP)
- Certifications: Google Cybersecurity Professional Certificate, Cisco Networking Basics, TryHackMe Pre-Security

Job Details:
- Job Title: {job_title}
- Company: {company_name}
- Job Description: {job_description[:500] if job_description else 'Remote cybersecurity/IT position'}

Instructions:
- Write a compelling, professional cover letter (250-300 words)
- Personalize it for this specific job and company
- Highlight relevant skills and experience
- Professional but enthusiastic tone
- Do NOT use placeholders like [Your Name] - use the actual details provided
- End with a strong call to action
- Format: Just the letter body, no subject line needed"""

    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "Content-Type": "application/json",
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01"
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 1000,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            cover_letter = data["content"][0]["text"]
            return cover_letter
        else:
            print(f"    ⚠️ API error {response.status_code}, using default cover letter")
            return get_default_cover_letter(job_title, company_name)
            
    except Exception as e:
        print(f"    ⚠️ Cover letter generation failed: {e}")
        return get_default_cover_letter(job_title, company_name)

def get_default_cover_letter(job_title, company_name):
    """API fail වුනොත් default cover letter"""
    return f"""Dear Hiring Manager,

I am writing to express my strong interest in the {job_title} position at {company_name}. As a Cybersecurity Analyst with over 4 years of hands-on experience in IT systems security, network operations, and technical support, I am confident in my ability to make a significant contribution to your team.

Throughout my career at the Department of History and Archaeology, University of Ruhuna, I have developed expertise in securing enterprise networks, analyzing threats, and implementing robust security measures. My proficiency in firewalls, SIEM tools, penetration testing, and risk assessment has enabled me to effectively safeguard critical infrastructure.

Currently pursuing my BSc in Cyber Security & Network Administration at the University of Skövde, Sweden, I am committed to staying at the forefront of cybersecurity developments. My Google Cybersecurity Professional Certificate and Cisco certifications further demonstrate my dedication to professional development.

Key strengths I would bring to {company_name}:
• Network security and monitoring (LAN/WAN/DNS/DHCP)
• SIEM tools operation and threat analysis
• Active Directory and Linux systems administration
• Technical support and troubleshooting

I am excited about the opportunity to bring my cybersecurity expertise to {company_name} and contribute to protecting your critical systems. I would welcome the chance to discuss how my background aligns with your needs.

Best regards,
Ravidu Pabasara
{EMAIL} | {PHONE}"""

if __name__ == "__main__":
    # Test cover letter generation
    print("Testing cover letter generation...")
    letter = generate_cover_letter(
        "Cybersecurity Analyst", 
        "Test Company",
        "We are looking for a security analyst with SIEM experience"
    )
    print(letter)
