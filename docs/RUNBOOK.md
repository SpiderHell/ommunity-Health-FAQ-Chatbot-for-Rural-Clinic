# Community Health Chatbot — Clinic Staff Runbook

## Daily Operation (No Developer Required)

### Monitoring the Chatbot

1. **Check the Dashboard**
   - Open the Streamlit app URL
   - Verify the sidebar shows "✅ Connected"
   - Review any flagged answers (marked with ⚠️)

2. **Review Flagged Answers**
   - Answers marked "needs_human_review" require staff verification
   - Check the safety level: urgent answers always need immediate follow-up
   - Update clinic documents if answers are consistently wrong

3. **Adding New Clinic Documents**
   - Save new PDFs to the `data/documents/` folder
   - Click **🔄 Re-ingest** on the system status page
   - Wait for confirmation

### Patient Safety Protocol

| Safety Level | Action Required |
|--------------|----------------|
| 🚨 URGENT | Patient directed to 911/ER immediately. Staff follow up. |
| ⚠️ CAUTION | Suggest patient contact clinic. Flag for review. |
| ✅ SAFE | Standard FAQ answer. No action needed. |
| ❓ OUT OF SCOPE | Redirect to front desk. |

### When to Override the Chatbot

- Patient describes symptoms that sound more serious than chatbot detected
- Chatbot gives incorrect clinic hours or contact info
- Patient is distressed and needs human connection

**How to override:** Simply take over the conversation — the chatbot is advisory, staff decide.

### Handling Hindi Language Questions

- The chatbot auto-detects Hindi and responds in Hindi
- If translation seems wrong, use the English answer shown in the expander
- For complex medical terms, the chatbot may keep English words with Hindi explanation

### Common Issues

| Issue | Solution |
|-------|----------|
| "No documents found" | Add clinic PDFs to `data/documents/` and re-ingest |
| Wrong answers | Check PDF quality and update documents |
| Hindi not working | Verify `ENABLE_HINDI=true` in environment |
| API offline | Check internet, then contact tech lead |
| Safety misclassifications | Report immediately — this is critical |

## Contact
- Tech Lead: [YOUR CONTACT]
- Clinic Supervisor: [YOUR CONTACT]
- Emergency: 911
