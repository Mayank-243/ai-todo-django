from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import Task

#  Landing Page
def landing(request):
    return render(request, 'landing.html')


#  Signup
def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)   # auto login hota hai 
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'signup.html', {'form': form})


#  Dashboar user ke hisab se
@login_required
def home(request):
    tasks = Task.objects.filter(user=request.user, is_completed=False)
    completed_tasks = Task.objects.filter(user=request.user, is_completed=True)

    return render(request, 'home.html', {
        'tasks': tasks,
        'completed_tasks': completed_tasks
    })



#  Add Task
@login_required
def addTask(request):
    if request.method == "POST":
        task = request.POST.get('task')
        if task:
            Task.objects.create(task=task, user=request.user)

    return redirect('home')


#  Delete
@login_required
def delete_Task(request, id):
    task = get_object_or_404(Task, id=id)
    task.delete()
    return redirect('home')


#  Mark Done
@login_required
def mark_as_done(request, id):
    task = get_object_or_404(Task, id=id)
    task.is_completed = True
    task.save()
    return redirect('home')


#  Mark Undone
@login_required
def mark_as_undone(request, id):
    task = get_object_or_404(Task, id=id)
    task.is_completed = False
    task.save()
    return redirect('home')

@login_required
def edit_task(request, id):
    get_task = get_object_or_404(Task, pk=id)
    if request.method == 'POST':
        new_task = request.POST.get('task')
        get_task.task = new_task
        get_task.save()
        return redirect('home')
    else:
        return render(request, 'edit_task.html', {'get_task': get_task})
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from groq import Groq

from .models import Task, AIHistory


client = Groq(api_key=settings.GROQ_API_KEY)


def get_user_context(user):
    """
    Basic RAG:
    User ke recent tasks ko context ke form me LLM ko bhejna.
    """
    recent_tasks = Task.objects.filter(user=user).order_by("-created_at")[:5]

    if not recent_tasks:
        return "No previous tasks found."

    return "\n".join([f"- {task.task}" for task in recent_tasks])


def generate_ai_steps(main_task, context):
    """
    LLM call:
    Main task + history context se AI subtasks generate karega.
    """
    prompt = f"""
You are a smart productivity assistant.

User's main task:
{main_task}

User's recent task history you ans base on the previous history asked by the user :
{context}

Your job:
Break the main task into exactly 5 small actionable steps.on the bais of previous history


Rules:
- Give only numbered list
- Each step should be short and clear
- Do not add extra explanation
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "You convert big goals into small actionable tasks."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content


def clean_ai_steps(ai_text):
    """
    AI response ko clean list me convert karta hai.
    """
    steps = []

    for line in ai_text.split("\n"):
        clean_line = line.strip()

        if clean_line:
            clean_line = clean_line.lstrip("1234567890. )-")
            clean_line = clean_line.strip()

            if clean_line:
                steps.append(clean_line)

    return steps



@login_required
def ai_history(request):
    histories = AIHistory.objects.filter(user=request.user).order_by("-created_at")

    return render(request, "ai_history.html", {
        "histories": histories
    })
    
    
    
@login_required 
def ai_breakdown(request):
    print("AI BREAKDOWN VIEW CALLED")

    if request.method == "POST":
        main_task = request.POST.get("task")
        print("TASK:", main_task)

        context = get_user_context(request.user)
        ai_text = generate_ai_steps(main_task, context)
        print("AI TEXT:", ai_text)

        AIHistory.objects.create(
            user=request.user,
            main_task=main_task,
            ai_response=ai_text,
            status="pending"
        )

        return redirect("ai_history")

    return redirect("home")

@login_required
def approve_ai(request, id):
    history = get_object_or_404(AIHistory, id=id, user=request.user)

    if history.status != "pending":
        messages.warning(request, "This AI response is already processed.")
        return redirect("ai_history")

    steps = clean_ai_steps(history.ai_response)

    for step in steps:
        Task.objects.create(
            user=request.user,
            task=step,
            is_ai_generated=True,
            main_task=history.main_task
        )

    history.status = "approved"
    history.save()

    messages.success(request, "AI tasks approved and added.")
    return redirect("home")


@login_required
def reject_ai(request, id):
    history = get_object_or_404(AIHistory, id=id, user=request.user)

    history.status = "rejected"
    history.save()

    messages.info(request, "AI response rejected.")
    return redirect("ai_history")