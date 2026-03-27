# -*- coding: utf-8 -*-
"""
Organizations Serializers - Stateless
=====================================
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class IndustrySerializer(serializers.Serializer):
    """Industry serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=100)
    slug = serializers.CharField(read_only=True)
    description = serializers.CharField(required=False, allow_blank=True)
    icon = serializers.CharField(max_length=50, required=False)
    is_active = serializers.BooleanField(default=True)


class OrganizationLocationSerializer(serializers.Serializer):
    """Organization location serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=100)
    address = serializers.CharField(required=False, allow_blank=True)
    city = serializers.CharField(max_length=100)
    country = serializers.CharField(max_length=100)
    is_headquarters = serializers.BooleanField(default=False)
    phone = serializers.CharField(max_length=20, required=False)
    email = serializers.EmailField(required=False)


class OrganizationMemberSerializer(serializers.Serializer):
    """Organization member serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField()
    user_email = serializers.EmailField(read_only=True)
    user_name = serializers.CharField(read_only=True)
    role = serializers.ChoiceField(
        choices=['owner', 'admin', 'recruiter', 'hiring_manager', 'member'],
        default='member'
    )
    title = serializers.CharField(max_length=100, required=False)
    department = serializers.CharField(max_length=100, required=False)
    is_active = serializers.BooleanField(default=True)
    joined_at = serializers.DateTimeField(read_only=True)


class OrganizationListSerializer(serializers.Serializer):
    """Organization list serializer - minimal fields."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(read_only=True)
    slug = serializers.CharField(read_only=True)
    logo_url = serializers.URLField(read_only=True, allow_null=True)
    tagline = serializers.CharField(read_only=True)
    city = serializers.CharField(read_only=True)
    country = serializers.CharField(read_only=True)
    industry_name = serializers.CharField(read_only=True)
    org_type = serializers.CharField(read_only=True)
    company_size = serializers.CharField(read_only=True)
    is_verified = serializers.BooleanField(read_only=True)
    followers_count = serializers.IntegerField(read_only=True)
    opportunities_count = serializers.IntegerField(read_only=True)


class OrganizationSerializer(serializers.Serializer):
    """Full organization serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=200)
    slug = serializers.CharField(read_only=True)
    industry_id = serializers.UUIDField(required=False, allow_null=True)
    industry_name = serializers.CharField(read_only=True)
    org_type = serializers.ChoiceField(
        choices=['company', 'startup', 'ngo', 'government', 'educational', 'other'],
        default='company'
    )
    company_size = serializers.ChoiceField(
        choices=['1-10', '11-50', '51-200', '201-500', '501-1000', '1001-5000', '5000+'],
        required=False
    )
    founded_year = serializers.IntegerField(required=False, allow_null=True)

    # Branding
    logo_url = serializers.URLField(required=False, allow_blank=True)
    cover_image_url = serializers.URLField(required=False, allow_blank=True)
    tagline = serializers.CharField(max_length=200, required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True)

    # Location
    city = serializers.CharField(max_length=100, required=False)
    country = serializers.CharField(max_length=100, required=False)
    address = serializers.CharField(required=False, allow_blank=True)

    # Contact
    website = serializers.URLField(required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)

    # Social
    linkedin_url = serializers.URLField(required=False, allow_blank=True)
    twitter_url = serializers.URLField(required=False, allow_blank=True)
    facebook_url = serializers.URLField(required=False, allow_blank=True)

    # Status
    status = serializers.ChoiceField(
        choices=['pending', 'verified', 'suspended'],
        default='pending'
    )
    is_verified = serializers.BooleanField(read_only=True)

    # Stats
    followers_count = serializers.IntegerField(read_only=True)
    opportunities_count = serializers.IntegerField(read_only=True)

    # Nested
    locations = OrganizationLocationSerializer(many=True, read_only=True)

    # Timestamps
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class OrganizationCreateSerializer(serializers.Serializer):
    """Serializer for creating organization."""
    name = serializers.CharField(max_length=200)
    industry_id = serializers.UUIDField(required=False, allow_null=True)
    org_type = serializers.ChoiceField(
        choices=['company', 'startup', 'ngo', 'government', 'educational', 'other'],
        default='company'
    )
    company_size = serializers.ChoiceField(
        choices=['1-10', '11-50', '51-200', '201-500', '501-1000', '1001-5000', '5000+'],
        required=False
    )
    city = serializers.CharField(max_length=100, required=False)
    country = serializers.CharField(max_length=100, required=False)
    website = serializers.URLField(required=False, allow_blank=True)
    tagline = serializers.CharField(max_length=200, required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True)


class OpportunityListSerializer(serializers.Serializer):
    """Opportunity list serializer - minimal fields."""
    id = serializers.UUIDField(read_only=True)
    title = serializers.CharField(read_only=True)
    slug = serializers.CharField(read_only=True)
    organization_id = serializers.UUIDField(read_only=True)
    organization_name = serializers.CharField(read_only=True)
    organization_logo = serializers.URLField(read_only=True, allow_null=True)
    city = serializers.CharField(read_only=True)
    country = serializers.CharField(read_only=True)
    location = serializers.CharField(read_only=True)
    remote_policy = serializers.CharField(read_only=True)
    opportunity_type = serializers.CharField(read_only=True)
    experience_level = serializers.CharField(read_only=True)
    salary_min = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True, allow_null=True)
    salary_max = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True, allow_null=True)
    salary_currency = serializers.CharField(read_only=True)
    is_featured = serializers.BooleanField(read_only=True)
    is_urgent = serializers.BooleanField(read_only=True)
    deadline = serializers.DateField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    applications_count = serializers.IntegerField(read_only=True)


class OpportunitySerializer(serializers.Serializer):
    """Full opportunity serializer."""
    id = serializers.UUIDField(read_only=True)
    organization_id = serializers.UUIDField()
    organization_name = serializers.CharField(read_only=True)
    organization_logo = serializers.URLField(read_only=True, allow_null=True)

    title = serializers.CharField(max_length=200)
    slug = serializers.CharField(read_only=True)
    summary = serializers.CharField(max_length=500, required=False, allow_blank=True)
    description = serializers.CharField()
    requirements = serializers.CharField(required=False, allow_blank=True)
    responsibilities = serializers.CharField(required=False, allow_blank=True)
    qualifications = serializers.CharField(required=False, allow_blank=True)
    benefits = serializers.CharField(required=False, allow_blank=True)

    # Type & Level
    opportunity_type = serializers.ChoiceField(
        choices=['full_time', 'part_time', 'contract', 'internship', 'freelance', 'volunteer']
    )
    experience_level = serializers.ChoiceField(
        choices=['entry', 'junior', 'mid', 'senior', 'lead', 'executive']
    )
    category = serializers.CharField(max_length=100, required=False)
    min_experience_years = serializers.IntegerField(default=0)

    # Location
    city = serializers.CharField(max_length=100, required=False)
    country = serializers.CharField(max_length=100, required=False)
    location = serializers.CharField(max_length=200, required=False)
    remote_policy = serializers.ChoiceField(
        choices=['onsite', 'hybrid', 'remote', 'flexible'],
        default='onsite'
    )

    # Compensation
    salary_min = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    salary_max = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    salary_currency = serializers.CharField(max_length=3, default='ZAR')
    salary_period = serializers.ChoiceField(
        choices=['hourly', 'monthly', 'yearly'],
        default='monthly'
    )
    hide_salary = serializers.BooleanField(default=False)

    # Skills
    required_skills = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    preferred_skills = serializers.ListField(child=serializers.CharField(), required=False, default=list)

    # Details
    positions_available = serializers.IntegerField(default=1)
    deadline = serializers.DateField(required=False, allow_null=True)
    start_date = serializers.DateField(required=False, allow_null=True)
    external_apply_url = serializers.URLField(required=False, allow_blank=True)

    # Status & Flags
    status = serializers.ChoiceField(
        choices=['draft', 'published', 'closed', 'paused'],
        default='draft'
    )
    is_featured = serializers.BooleanField(default=False)
    is_urgent = serializers.BooleanField(default=False)

    # Stats
    views_count = serializers.IntegerField(read_only=True)
    applications_count = serializers.IntegerField(read_only=True)

    # Timestamps
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    published_at = serializers.DateTimeField(read_only=True, allow_null=True)


class OpportunityCreateSerializer(serializers.Serializer):
    """Serializer for creating opportunity."""
    organization_id = serializers.UUIDField()
    title = serializers.CharField(max_length=200)
    description = serializers.CharField()
    opportunity_type = serializers.ChoiceField(
        choices=['full_time', 'part_time', 'contract', 'internship', 'freelance', 'volunteer']
    )
    experience_level = serializers.ChoiceField(
        choices=['entry', 'junior', 'mid', 'senior', 'lead', 'executive']
    )
    city = serializers.CharField(max_length=100, required=False)
    country = serializers.CharField(max_length=100, required=False)
    remote_policy = serializers.ChoiceField(
        choices=['onsite', 'hybrid', 'remote', 'flexible'],
        default='onsite'
    )
    required_skills = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    deadline = serializers.DateField(required=False, allow_null=True)

