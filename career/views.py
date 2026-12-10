import json, os, re
from collections import Counter
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
from .models import ResumeAnalysis, InterviewResult

STOP = set('the and for with from that this your you are our their have has will can job role work experience skills ability strong good using use knowledge plus into across about years year'.split())
ROLE_QUESTIONS = {
 'software developer': ['Explain a project where you used object-oriented programming.','How do you debug a difficult production issue?','What is the difference between an array and a linked list?','How do you write maintainable and testable code?','Describe a time you learned a new technology quickly.'],
 'data analyst': ['How do you handle missing or inconsistent data?','Explain the difference between INNER JOIN and LEFT JOIN.','How would you communicate an unexpected trend to a stakeholder?','Describe a dashboard you would build for a business team.','How do you validate the accuracy of an analysis?'],
 'python developer': ['What is the difference between a list and a tuple?','Explain decorators and give a practical use case.','How do you handle exceptions in a Python application?','What are generators and when would you use them?','Describe how you would optimize a slow Python script.'],
 'default': ['Tell me about yourself and the experience most relevant to this role.','Describe a challenging problem you solved and your approach.','What strengths would you bring to this position?','Tell me about a time you received feedback and acted on it.','Why are you interested in this role?']
}

def home(request):
    return render(request,'index.html')

@login_required
def dashboard(request):
    analyses=ResumeAnalysis.objects.filter(user=request.user).order_by('-created_at')[:5]
    interviews=InterviewResult.objects.filter(user=request.user).order_by('-created_at')[:5]
    avg=round(sum(x.score for x in analyses)/len(analyses)) if analyses else 0
    return render(request,'dashboard.html',{'analyses':analyses,'interviews':interviews,'avg_score':avg,'analysis_count':ResumeAnalysis.objects.filter(user=request.user).count(),'interview_count':InterviewResult.objects.filter(user=request.user).count()})

def register(request):
    if request.method=='POST':
        username=request.POST.get('username','').strip(); email=request.POST.get('email','').strip(); password=request.POST.get('password','')
        if not username or not email or len(password)<8:
            messages.error(request,'Enter a username, valid email and password with at least 8 characters.')
        elif User.objects.filter(username=username).exists() or User.objects.filter(email=email).exists():
            messages.error(request,'That username or email is already registered.')
        else:
            user=User.objects.create_user(username=username,email=email,password=password); login(request,user); return redirect('dashboard')
    return render(request,'auth.html',{'mode':'register'})

def login_view(request):
    if request.method=='POST':
        user=authenticate(request,username=request.POST.get('username',''),password=request.POST.get('password',''))
        if user: login(request,user); return redirect('dashboard')
        messages.error(request,'Invalid username or password.')
    return render(request,'auth.html',{'mode':'login'})

def logout_view(request):
    logout(request); return redirect('home')

@login_required
def ats_page(request): return render(request,'ats.html')

@login_required
@require_POST
def ats_analyze(request):
    f=request.FILES.get('resume'); jd=request.POST.get('job_description','').strip(); role=request.POST.get('role','').strip()
    if not f or not jd: return JsonResponse({'error':'Upload a resume and paste the job description.'},status=400)
    if f.size>5*1024*1024: return JsonResponse({'error':'Please upload a file smaller than 5 MB.'},status=400)
    name=f.name.lower(); content=''
    try:
        if name.endswith('.pdf'):
            from pypdf import PdfReader
            reader=PdfReader(f); content=' '.join((p.extract_text() or '') for p in reader.pages)
        elif name.endswith('.docx'):
            from docx import Document
            doc=Document(f); content=' '.join(p.text for p in doc.paragraphs)
        elif name.endswith('.txt'): content=f.read().decode('utf-8',errors='ignore')
        else: return JsonResponse({'error':'Supported formats: PDF, DOCX and TXT.'},status=400)
    except Exception: return JsonResponse({'error':'We could not read this file. Try exporting it as a text-based PDF or DOCX.'},status=400)
    if not content.strip(): return JsonResponse({'error':'No readable text found. This may be a scanned PDF; upload a text-based PDF or DOCX.'},status=400)
    def terms(s):
        words=re.findall(r'[a-zA-Z][a-zA-Z0-9+#.]{1,}',s.lower())
        return {w for w in words if w not in STOP and len(w)>2}
    jd_terms=terms(jd); resume_terms=terms(content); matched=sorted(jd_terms & resume_terms); missing=sorted(jd_terms-resume_terms)
    coverage=(len(matched)/max(1,len(jd_terms)))*100
    structure=sum(bool(re.search(p,content,re.I)) for p in [r'\b(summary|objective)\b',r'\b(experience|internship)\b',r'\b(education|qualification)\b',r'\b(skills|technical skills)\b',r'\b(projects?)\b'])
    score=max(0,min(100,round(coverage*.78+structure*4.4)))
    suggestions=[]
    if missing: suggestions.append('Add relevant evidence for these job-description terms where truthful: '+', '.join(missing[:12])+'.')
    if structure<4: suggestions.append('Add clearly labelled sections for summary, skills, experience, education and projects where applicable.')
    if not re.search(r'\b(achieved|improved|reduced|increased|built|developed|delivered|automated)\b',content,re.I): suggestions.append('Rewrite experience and project bullets to show action, measurable result and business impact.')
    suggestions.append('Use a simple single-column layout, consistent dates and standard section headings; avoid tables, text boxes and decorative icons in the ATS copy.')
    if os.getenv('OPENAI_API_KEY'):
        try:
            from openai import OpenAI
            client=OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            prompt=f"Review this resume excerpt against the job description. Return a JSON object with a key named suggestions containing exactly 3 concise, truthful improvement strings. Do not invent experience.\nJOB DESCRIPTION: {jd[:5000]}\nRESUME: {content[:5000]}"
            completion=client.chat.completions.create(model=os.getenv('OPENAI_MODEL','gpt-4o-mini'),messages=[{'role':'user','content':prompt}],response_format={'type':'json_object'})
            parsed=json.loads(completion.choices[0].message.content or '{}')
            ai_suggestions=parsed.get('suggestions',[])
            if isinstance(ai_suggestions,list): suggestions=ai_suggestions[:3]+suggestions[:2]
        except Exception:
            pass
    analysis=ResumeAnalysis.objects.create(user=request.user,file_name=f.name,role=role,score=score,matched=matched[:60],missing=missing[:60],suggestions=suggestions)
    return JsonResponse({'score':score,'matched':matched[:30],'missing':missing[:30],'suggestions':suggestions,'id':analysis.id,'note':'This is an estimate based on extracted text and keyword coverage, not a guarantee of how a specific employer ATS will rank the resume.'})

@login_required
def interview_page(request): return render(request,'interview.html',{'roles':list(ROLE_QUESTIONS.keys())[:-1]})

@login_required
@require_POST
def evaluate_answer(request):
    try: data=json.loads(request.body.decode('utf-8')); role=data.get('role','General'); question=data.get('question',''); answer=data.get('answer','').strip()
    except Exception: return JsonResponse({'error':'Invalid request.'},status=400)
    if not question or len(answer)<8: return JsonResponse({'error':'Please provide a more complete answer.'},status=400)
    words=re.findall(r"\b[\w']+\b",answer); lower=answer.lower()
    structure_terms=['because','therefore','result','impact','learned','improved','measured','for example','first','then']
    evidence=sum(1 for x in structure_terms if x in lower)
    score=max(35,min(95,round(42+min(len(words),120)*.25+evidence*3)))
    feedback=[]
    if len(words)<35: feedback.append('Add more detail: explain the situation, your specific action and the outcome.')
    else: feedback.append('Good level of detail. Keep the answer focused on your own contribution.')
    if not any(x in lower for x in ['result','impact','improved','reduced','increased','saved','delivered']): feedback.append('Include a measurable result or clear impact to make the answer stronger.')
    if not any(x in lower for x in ['i ', 'my ']): feedback.append('Use “I” statements to make your individual contribution clear.')
    feedback.append('A useful structure is STAR: Situation, Task, Action and Result.')
    ai_used=False
    if os.getenv('OPENAI_API_KEY'):
        try:
            from openai import OpenAI
            client=OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            prompt=f"You are a supportive interview coach. Evaluate this candidate answer for the role {role}. Question: {question}. Answer: {answer[:6000]}. Return JSON with integer score from 0 to 100 and feedback as an array of 3 concise actionable strings. Be fair to an entry-level candidate. Do not infer facts."
            completion=client.chat.completions.create(model=os.getenv('OPENAI_MODEL','gpt-4o-mini'),messages=[{'role':'user','content':prompt}],response_format={'type':'json_object'})
            parsed=json.loads(completion.choices[0].message.content or '{}')
            ai_score=parsed.get('score'); ai_feedback=parsed.get('feedback')
            if isinstance(ai_score,int) and isinstance(ai_feedback,list): score=max(0,min(100,ai_score)); feedback=[str(x)[:400] for x in ai_feedback[:5]]; ai_used=True
        except Exception:
            pass
    InterviewResult.objects.create(user=request.user,role=role,question=question,answer=answer,score=score,feedback=feedback)
    return JsonResponse({'score':score,'feedback':feedback,'word_count':len(words),'note':'AI-generated coaching.' if ai_used else 'Practice-mode evaluation uses a transparent rubric. Configure an AI provider key on the server for model-generated coaching.'})
