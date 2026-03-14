from django.shortcuts import render, get_object_or_404
from django.template.loader import render_to_string
from django.template import TemplateDoesNotExist
# ACEASTA ESTE LINIA CARE LIPSEA:
from .models import Subject, Chapter
import random, os
from bs4 import BeautifulSoup
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.template.loader import render_to_string
from .models import Subject, Chapter

def index(request, subject_slug=None):
    subjects = Subject.objects.all()
    selected_subject = None
    chapters = []

    if subject_slug:
        selected_subject = get_object_or_404(Subject, slug=subject_slug)
        chapters_db = selected_subject.chapters.all()
        
        for ch in chapters_db:
            # Construim calea de baza: education/materials/math/algebra
            base_path = f'education/materials/{selected_subject.slug}/{ch.slug}'
            
            # 1. Incarcam Teoria (.html)
            try:
                ch.theory_content = render_to_string(f'{base_path}.html')
            except TemplateDoesNotExist:
                ch.theory_content = f"<p style='color:red'>Teoria locală nu a fost găsită la: {base_path}.html</p>"
                
            # 2. Incarcam Exercitiile (_exercises.html)
            try:
                ch.exercise_content = render_to_string(f'{base_path}_exercises.html')
            except TemplateDoesNotExist:
                ch.exercise_content = f"<p>Nu există exerciții locale pentru acest capitol ({ch.slug}_exercises.html).</p>"
            
            chapters.append(ch)

    context = {
        'subjects': subjects,
        'selected_subject': selected_subject,
        'chapters': chapters,
    }
    return render(request, 'education/index.html', context)

from django.http import JsonResponse

def check_answer_secure(request):
    if request.method == "POST":
        exercise_id = request.POST.get('id')
        user_answer = request.POST.get('answer').strip().lower()
        
        exercise = get_object_or_404(Exercise, id=exercise_id)
        
        if user_answer == exercise.correct_answer.lower():
            return JsonResponse({'status': 'correct'})
        else:
            return JsonResponse({'status': 'incorrect'})
        
import random
from django.shortcuts import render, get_object_or_404
from .models import Subject, Chapter, Exercise

def start_test(request):
    if request.method == "POST":
        chapter_slugs = request.POST.getlist('chapters')
        num_questions = int(request.POST.get('num_questions', 10))
        duration = int(request.POST.get('duration', 20))
        
        all_extracted_questions = []

        # Preluăm materia (presupunem că toate capitolele sunt din aceeași materie selectată)
        # Luăm primul capitol pentru a identifica folderul materiei
        if not chapter_slugs:
            return redirect('index')
            
        first_ch = get_object_or_404(Chapter, slug=chapter_slugs[0])
        subject_slug = first_ch.subject.slug

        for slug in chapter_slugs:
            file_path = os.path.join(settings.BASE_DIR, 'education', 'templates', 'education', 'materials', subject_slug, f'{slug}_exercises.html')
            
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    soup = BeautifulSoup(f.read(), 'html.parser')
                    # Căutăm toate div-urile cu clasa local-quiz-item
                    items = soup.find_all('div', class_='local-quiz-item')
                    
                    for index, item in enumerate(items):
                        all_extracted_questions.append({
                            'id': f"{slug}_{index}", # ID temporar pentru sesiune
                            'question_text': str(item.find('p')) if item.find('p') else item.decode_contents(),
                            'correct_answer': item.get('data-answer', '').strip(),
                            'hint': item.get('data-hint', '')
                        })

        # Amestecăm și tăiem întrebările
        random.shuffle(all_extracted_questions)
        questions = all_extracted_questions[:num_questions]

        # Salvăm răspunsurile corecte în sesiune (pentru a nu le trimite în HTML)
        # Astfel, Inspect Element rămâne inutil pentru trișat
        request.session['current_test_answers'] = {q['id']: q['correct_answer'] for q in questions}

        return render(request, 'education/test_run.html', {
            'questions': questions,
            'duration': duration,
            'total': len(questions)
        })
    return redirect('index')

def submit_test(request):
    if request.method == "POST":
        # Preluăm răspunsurile corecte salvate în sesiune
        correct_answers_map = request.session.get('current_test_answers', {})
        score = 0
        results = []

        for key, value in request.POST.items():
            if key.startswith('ans_'):
                q_id = key.replace('ans_', '')
                user_ans = value.strip().lower()
                real_ans = correct_answers_map.get(q_id, '').strip().lower()

                is_correct = (user_ans == real_ans)
                if is_correct:
                    score += 1
                
                results.append({
                    'correct': is_correct,
                    'real_ans': real_ans
                })

        return render(request, 'education/test_result.html', {
            'score': score,
            'total': len(results),
            'results': results
        })
    return redirect('index')