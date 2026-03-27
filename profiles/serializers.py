# -*- coding: utf-8 -*-
"""
Profiles Serializers - Stateless
================================
Serializers for API request/response validation.
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class SkillSerializer(serializers.Serializer):
    """Skill serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=100)
    slug = serializers.CharField(read_only=True)
    category = serializers.CharField(max_length=50, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    is_verified = serializers.BooleanField(read_only=True)


class TalentSkillSerializer(serializers.Serializer):
    """Talent skill serializer."""
    id = serializers.UUIDField(read_only=True)
    skill_id = serializers.UUIDField(write_only=True)
    skill_name = serializers.CharField(read_only=True)
    skill_category = serializers.CharField(read_only=True)
    level = serializers.ChoiceField(
        choices=['beginner', 'intermediate', 'advanced', 'expert'],
        default='intermediate'
    )
    years_of_experience = serializers.IntegerField(default=0, min_value=0)
    is_primary = serializers.BooleanField(default=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class EducationSerializer(serializers.Serializer):
    """Education serializer."""
    id = serializers.UUIDField(read_only=True)
    institution = serializers.CharField(max_length=200)
    degree = serializers.CharField(max_length=100, required=False)
    field_of_study = serializers.CharField(max_length=100, required=False)
    level = serializers.ChoiceField(
        choices=['high_school', 'certificate', 'diploma', 'bachelors', 'masters', 'doctorate', 'other'],
        required=False
    )
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False, allow_null=True)
    is_current = serializers.BooleanField(default=False)
    grade = serializers.CharField(max_length=20, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class WorkExperienceSerializer(serializers.Serializer):
    """Work experience serializer."""
    id = serializers.UUIDField(read_only=True)
    company = serializers.CharField(max_length=200)
    title = serializers.CharField(max_length=200)
    location = serializers.CharField(max_length=200, required=False)
    employment_type = serializers.ChoiceField(
        choices=['full_time', 'part_time', 'contract', 'freelance', 'internship', 'volunteer'],
        required=False
    )
    start_date = serializers.DateField()
    end_date = serializers.DateField(required=False, allow_null=True)
    is_current = serializers.BooleanField(default=False)
    description = serializers.CharField(required=False, allow_blank=True)
    achievements = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class CertificationSerializer(serializers.Serializer):
    """Certification serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=200)
    issuing_organization = serializers.CharField(max_length=200)
    credential_id = serializers.CharField(max_length=100, required=False)
    credential_url = serializers.URLField(required=False, allow_blank=True)
    issue_date = serializers.DateField(required=False)
    expiry_date = serializers.DateField(required=False, allow_null=True)
    does_not_expire = serializers.BooleanField(default=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class TalentLanguageSerializer(serializers.Serializer):
    """Language serializer."""
    id = serializers.UUIDField(read_only=True)
    language = serializers.CharField(max_length=50)
    proficiency = serializers.ChoiceField(
        choices=['basic', 'conversational', 'professional', 'fluent', 'native']
    )
    created_at = serializers.DateTimeField(read_only=True)


class TalentProfileSerializer(serializers.Serializer):
    """Full profile serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField(read_only=True)
    email = serializers.EmailField(read_only=True)
    first_name = serializers.CharField(read_only=True)
    last_name = serializers.CharField(read_only=True)

    # Personal
    headline = serializers.CharField(max_length=200, required=False)
    bio = serializers.CharField(required=False, allow_blank=True)
    gender = serializers.ChoiceField(choices=['male', 'female', 'other', 'prefer_not_to_say'], required=False)
    date_of_birth = serializers.DateField(required=False, allow_null=True)

    # Location
    country = serializers.CharField(max_length=100, required=False)
    city = serializers.CharField(max_length=100, required=False)
    address = serializers.CharField(required=False, allow_blank=True)
    timezone = serializers.CharField(max_length=50, required=False)

    # Contact
    phone = serializers.CharField(max_length=20, required=False)
    secondary_email = serializers.EmailField(required=False, allow_blank=True)

    # Professional
    current_job_title = serializers.CharField(max_length=200, required=False)
    current_company = serializers.CharField(max_length=200, required=False)
    employment_status = serializers.ChoiceField(
        choices=['employed', 'unemployed', 'student', 'freelancer', 'self_employed'],
        required=False
    )
    years_of_experience = serializers.IntegerField(default=0, min_value=0)
    highest_education = serializers.CharField(max_length=50, required=False)

    # Preferences
    availability = serializers.ChoiceField(
        choices=['immediately', 'within_2_weeks', 'within_month', 'over_month', 'not_looking'],
        required=False
    )
    remote_preference = serializers.ChoiceField(
        choices=['onsite', 'hybrid', 'remote', 'any'],
        required=False
    )
    expected_salary = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    salary_currency = serializers.CharField(max_length=3, default='ZAR')
    salary_period = serializers.ChoiceField(choices=['hourly', 'monthly', 'yearly'], required=False)
    willing_to_relocate = serializers.BooleanField(default=False)
    preferred_locations = serializers.ListField(child=serializers.CharField(), required=False, default=list)

    # Social
    linkedin_url = serializers.URLField(required=False, allow_blank=True)
    github_url = serializers.URLField(required=False, allow_blank=True)
    portfolio_url = serializers.URLField(required=False, allow_blank=True)
    twitter_url = serializers.URLField(required=False, allow_blank=True)

    # Visibility
    is_public = serializers.BooleanField(default=True)
    is_searchable = serializers.BooleanField(default=True)
    is_open_to_opportunities = serializers.BooleanField(default=True)

    # Stats
    profile_views = serializers.IntegerField(read_only=True)
    profile_completeness = serializers.IntegerField(read_only=True)

    # Nested
    skills = TalentSkillSerializer(many=True, read_only=True)
    education = EducationSerializer(many=True, read_only=True)
    experience = WorkExperienceSerializer(many=True, read_only=True)
    certifications = CertificationSerializer(many=True, read_only=True)
    languages = TalentLanguageSerializer(many=True, read_only=True)

    # Timestamps
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class TalentProfileUpdateSerializer(serializers.Serializer):
    """Profile update serializer - writable fields only."""
    headline = serializers.CharField(max_length=200, required=False)
    bio = serializers.CharField(required=False, allow_blank=True)
    gender = serializers.ChoiceField(choices=['male', 'female', 'other', 'prefer_not_to_say'], required=False)
    date_of_birth = serializers.DateField(required=False, allow_null=True)
    country = serializers.CharField(max_length=100, required=False)
    city = serializers.CharField(max_length=100, required=False)
    address = serializers.CharField(required=False, allow_blank=True)
    timezone = serializers.CharField(max_length=50, required=False)
    phone = serializers.CharField(max_length=20, required=False)
    secondary_email = serializers.EmailField(required=False, allow_blank=True)
    current_job_title = serializers.CharField(max_length=200, required=False)
    current_company = serializers.CharField(max_length=200, required=False)
    employment_status = serializers.ChoiceField(
        choices=['employed', 'unemployed', 'student', 'freelancer', 'self_employed'],
        required=False
    )
    years_of_experience = serializers.IntegerField(min_value=0, required=False)
    highest_education = serializers.CharField(max_length=50, required=False)
    availability = serializers.ChoiceField(
        choices=['immediately', 'within_2_weeks', 'within_month', 'over_month', 'not_looking'],
        required=False
    )
    remote_preference = serializers.ChoiceField(
        choices=['onsite', 'hybrid', 'remote', 'any'],
        required=False
    )
    expected_salary = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    salary_currency = serializers.CharField(max_length=3, required=False)
    salary_period = serializers.ChoiceField(choices=['hourly', 'monthly', 'yearly'], required=False)
    willing_to_relocate = serializers.BooleanField(required=False)
    preferred_locations = serializers.ListField(child=serializers.CharField(), required=False)
    linkedin_url = serializers.URLField(required=False, allow_blank=True)
    github_url = serializers.URLField(required=False, allow_blank=True)
    portfolio_url = serializers.URLField(required=False, allow_blank=True)
    twitter_url = serializers.URLField(required=False, allow_blank=True)
    is_public = serializers.BooleanField(required=False)
    is_searchable = serializers.BooleanField(required=False)
    is_open_to_opportunities = serializers.BooleanField(required=False)


class TalentProfileListSerializer(serializers.Serializer):
    """Profile list serializer - minimal fields for listings."""
    id = serializers.UUIDField(read_only=True)
    headline = serializers.CharField(read_only=True)
    first_name = serializers.CharField(read_only=True)
    last_name = serializers.CharField(read_only=True)
    country = serializers.CharField(read_only=True)
    city = serializers.CharField(read_only=True)
    current_job_title = serializers.CharField(read_only=True)
    years_of_experience = serializers.IntegerField(read_only=True)
    availability = serializers.CharField(read_only=True)
    is_open_to_opportunities = serializers.BooleanField(read_only=True)

