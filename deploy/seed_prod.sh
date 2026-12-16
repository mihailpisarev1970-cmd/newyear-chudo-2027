#!/bin/sh
set -eu
cd /opt/new_year_2027
docker compose exec -T game python manage.py migrate --noinput
for command in load_starter_quest load_starter_quizzes load_battle_quiz_20 load_world_quiz_15 load_ded_moroz_quiz load_film_quiz load_zaychik_quiz; do
  docker compose exec -T game python manage.py "$command" --verbosity 0
done
docker compose exec -T game python manage.py shell -c "from game.models import Quiz,Quest,Question,QuestStage; print('quizzes',Quiz.objects.count(),'questions',Question.objects.count(),'quests',Quest.objects.count(),'stages',QuestStage.objects.count())"
