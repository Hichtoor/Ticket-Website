from django import forms

from apps.events.models import Event


class PurchaseForm(forms.Form):
    event_ids = forms.ModelMultipleChoiceField(
        queryset=Event.objects.none(),
        error_messages={
            "required": "Select at least one ticket.",
            "invalid_choice": "One or more selected events are not available.",
            "invalid_pk_value": "One or more selected events are not available.",
        },
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Evaluated per request: "upcoming" depends on the current time.
        self.fields["event_ids"].queryset = Event.objects.published().upcoming()
