import django_filters
from django.contrib.auth import get_user_model

User = get_user_model()


class UserFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(choices=User.Status.choices)
    is_verified = django_filters.BooleanFilter()
    department = django_filters.CharFilter(lookup_expr='icontains')
    created_after = django_filters.DateFilter(field_name='created_at', lookup_expr='date__gte')
    created_before = django_filters.DateFilter(field_name='created_at', lookup_expr='date__lte')
    role = django_filters.CharFilter(method='filter_by_role')

    class Meta:
        model = User
        fields = ['status', 'is_verified', 'department']

    def filter_by_role(self, queryset, name, value):
        return queryset.filter(
            user_roles__role__name__icontains=value,
            user_roles__is_active=True
        ).distinct()
