# -*- coding: utf-8 -*-
"""
Profiles API URLs - Stateless
=============================
All routes forward to Data Layer.
"""
from django.urls import path
from . import views

app_name = 'profiles'

urlpatterns = [
    # Profiles
    path('', views.profile_list, name='profile-list'),
    path('create/', views.profile_create, name='profile-create'),
    path('me/', views.profile_me, name='profile-me'),
    path('<uuid:profile_id>/', views.profile_detail, name='profile-detail'),
    path('<uuid:profile_id>/update/', views.profile_update, name='profile-update'),
    path('<uuid:profile_id>/delete/', views.profile_delete, name='profile-delete'),
    path('<uuid:profile_id>/increment-views/', views.profile_increment_views, name='profile-increment-views'),

    # Skills taxonomy
    path('skills/', views.skill_list, name='skill-list'),
    path('skills/categories/', views.skill_categories, name='skill-categories'),
    path('skills/search/', views.skill_search, name='skill-search'),

    # Talent skills (user's skills)
    path('talent-skills/', views.talent_skill_list, name='talent-skill-list'),
    path('talent-skills/add/', views.talent_skill_add, name='talent-skill-add'),
    path('talent-skills/bulk-add/', views.talent_skill_bulk_add, name='talent-skill-bulk-add'),
    path('talent-skills/<uuid:skill_id>/remove/', views.talent_skill_remove, name='talent-skill-remove'),

    # Education
    path('education/', views.education_list, name='education-list'),
    path('education/add/', views.education_add, name='education-add'),
    path('education/<uuid:education_id>/', views.education_update, name='education-update'),
    path('education/<uuid:education_id>/delete/', views.education_delete, name='education-delete'),

    # Work Experience
    path('experience/', views.experience_list, name='experience-list'),
    path('experience/add/', views.experience_add, name='experience-add'),
    path('experience/<uuid:experience_id>/', views.experience_update, name='experience-update'),
    path('experience/<uuid:experience_id>/delete/', views.experience_delete, name='experience-delete'),

    # Certifications
    path('certifications/', views.certification_list, name='certification-list'),
    path('certifications/add/', views.certification_add, name='certification-add'),
    path('certifications/<uuid:certification_id>/', views.certification_update, name='certification-update'),
    path('certifications/<uuid:certification_id>/delete/', views.certification_delete, name='certification-delete'),

    # Languages
    path('languages/', views.language_list, name='language-list'),
    path('languages/add/', views.language_add, name='language-add'),
    path('languages/<uuid:language_id>/', views.language_update, name='language-update'),
    path('languages/<uuid:language_id>/delete/', views.language_delete, name='language-delete'),

    # ==========================================================================
    # Connections & Networking
    # ==========================================================================
    path('connections/', views.connection_list, name='connection-list'),
    path('connections/requests/', views.connection_requests, name='connection-requests'),
    path('connections/suggestions/', views.connection_suggestions, name='connection-suggestions'),
    path('connections/<uuid:user_id>/connect/', views.connection_send_request, name='connection-send-request'),
    path('connections/<uuid:connection_id>/accept/', views.connection_accept, name='connection-accept'),
    path('connections/<uuid:connection_id>/decline/', views.connection_decline, name='connection-decline'),
    path('connections/<uuid:connection_id>/remove/', views.connection_remove, name='connection-remove'),

    # ==========================================================================
    # Mentorship
    # ==========================================================================
    path('mentors/', views.mentor_list, name='mentor-list'),
    path('mentors/search/', views.mentor_search, name='mentor-search'),
    path('mentors/become/', views.become_mentor, name='become-mentor'),
    path('mentors/my-mentors/', views.my_mentors, name='my-mentors'),
    path('mentors/my-mentees/', views.my_mentees, name='my-mentees'),
    path('mentors/<uuid:mentor_id>/', views.mentor_detail, name='mentor-detail'),
    path('mentors/<uuid:mentor_id>/request/', views.mentor_request, name='mentor-request'),
    path('mentors/requests/<uuid:request_id>/accept/', views.mentor_accept, name='mentor-accept'),
    path('mentors/requests/<uuid:request_id>/decline/', views.mentor_decline, name='mentor-decline'),

    # ==========================================================================
    # Progress & Goals
    # ==========================================================================
    path('progress/', views.progress_overview, name='progress-overview'),
    path('progress/stats/', views.progress_stats, name='progress-stats'),
    
    path('goals/', views.goal_list, name='goal-list'),
    path('goals/create/', views.goal_create, name='goal-create'),
    path('goals/<uuid:goal_id>/', views.goal_detail, name='goal-detail'),
    path('goals/<uuid:goal_id>/update/', views.goal_update, name='goal-update'),
    path('goals/<uuid:goal_id>/delete/', views.goal_delete, name='goal-delete'),
    path('goals/<uuid:goal_id>/complete/', views.goal_complete, name='goal-complete'),
    
    path('activities/', views.activity_list, name='activity-list'),
    path('activities/log/', views.activity_log, name='activity-log'),
    path('contributions/', views.contribution_list, name='contribution-list'),

    # ==========================================================================
    # Learning & Development
    # ==========================================================================
    path('learning/', views.learning_overview, name='learning-overview'),
    path('learning/courses/', views.learning_courses, name='learning-courses'),
    path('learning/courses/<uuid:course_id>/', views.learning_course_detail, name='learning-course-detail'),
    path('learning/courses/<uuid:course_id>/enroll/', views.learning_course_enroll, name='learning-course-enroll'),
    path('learning/courses/<uuid:course_id>/progress/', views.learning_course_progress, name='learning-course-progress'),
    path('learning/recommendations/', views.learning_recommendations, name='learning-recommendations'),
]
