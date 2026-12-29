from django.core.exceptions import ImproperlyConfigured
from django.forms.fields import BooleanField, ChoiceField
from django.template import engines
from django.utils.text import format_lazy
from django.utils.translation import gettext_lazy as _

from cms.models.pluginmodel import CMSPlugin
from cmsplugin_cascade.bootstrap5.breakpoint import Breakpoint
from cmsplugin_cascade.bootstrap5.plugin_base import CascadePluginMetaclass
from cmsplugin_cascade.bootstrap5.fields import AspectRatioChoiceField


class BootstrapUtilities(CascadePluginMetaclass):
    """
    Factory for building a class ``BootstrapUtilitiesMixin``. This class then is used as a mixin to
    all sorts of Bootstrap-5 plugins. Add this utility class to any plugin class by inheriting from
    BootstrapUtilities(…) while declaring the plugin class.
    """

    def __new__(cls, *args):
        class BootstrapUtilitiesMixin:
            def get_model_form(self, **kwargs):
                form_class = kwargs.get('form_class', self.form)

                class Meta(form_class.Meta):
                    fields_map = {
                        **form_class.Meta.fields_map,
                        'glossary': [*form_class.Meta.fields_map['glossary'], *form_fields.keys()],
                    }

                kwargs['form_class'] = type(self.form.__name__, (form_class,), {**form_fields, 'Meta': Meta})
                return super().get_model_form(**kwargs)

            @classmethod
            def get_css_classes(cls, instance):
                css_classes = super().get_css_classes(instance)
                for key in form_fields.keys():
                    if value := instance.glossary.get(key):
                        css_classes.append(value)
                return css_classes

        form_fields = {k: v for arg in args if isinstance(arg, property) for k, v in arg.fget(cls).items()}
        return BootstrapUtilitiesMixin

    @property
    def background_and_color(cls):
        choices = [
            ('', _("Default")),
            ('bg-primary text-white', _("Primary with white text")),
            ('bg-secondary text-white', _("Secondary with white text")),
            ('bg-success text-white', _("Success with white text")),
            ('bg-danger text-white', _("Danger with white text")),
            ('bg-warning text-white', _("Warning with white text")),
            ('bg-info text-white', _("Info with white text")),
            ('bg-light text-dark', _("Light with dark text")),
            ('bg-dark text-white', _("Dark with white text")),
            ('bg-white text-dark', _("White with dark text")),
            ('bg-transparent text-dark', _("Transparent with dark text")),
            ('bg-transparent text-white', _("Transparent with white text")),
        ]
        return {'background_and_color': ChoiceField(
            label=_("Background and color"),
            choices=choices,
            required=False,
            initial='',
        )}

    @property
    def margins(cls):
        form_fields = {}
        choices_format = [
            ('m-{}{}', _("4 sided margins ({})")),
            ('mx-{}{}', _("Horizontal margins ({})")),
            ('my-{}{}', _("Vertical margins ({})")),
            ('mt-{}{}', _("Top margin ({})")),
            ('me-{}{}', _("Right margin ({})")),
            ('mb-{}{}', _("Bottom margin ({})")),
            ('ms-{}{}', _("Left margin ({})")),
        ]
        sizes = list(range(0, 6)) + ['auto']
        previous_label = ''
        for bp in Breakpoint:
            if bp == Breakpoint.xs:
                choices = [(c.format('', s), format_lazy(l, s)) for c, l in choices_format for s in sizes]
                choices.insert(0, ('', _("No Margins")))
            else:
                choices = [(c.format(bp.name + '-', s), format_lazy(l, s)) for c, l in choices_format for s in sizes]
                choices.insert(0, ('', format_lazy(_("Inherit margin from {}"), previous_label)))
            previous_label = bp.label
            form_fields['margins_{}'.format(bp.name)] = ChoiceField(
                label=format_lazy(_("Margins for {breakpoint}"), breakpoint=bp.label),
                choices=choices,
                required=False,
                initial='',
            )
        return form_fields

    @property
    def vertical_margins(cls):
        form_fields = {}
        choices_format = [
            ('my-{}{}', _("Vertical margins ({})")),
            ('mt-{}{}', _("Top margin ({})")),
            ('mb-{}{}', _("Bottom margin ({})")),
        ]
        sizes = list(range(0, 6)) + ['auto']
        previous_label = ''
        for bp in Breakpoint:
            if bp == Breakpoint.xs:
                choices = [(c.format('', s), format_lazy(l, s)) for c, l in choices_format for s in sizes]
                choices.insert(0, ('', _("No Margins")))
            else:
                choices = [(c.format(bp.name + '-', s), format_lazy(l, s)) for c, l in choices_format for s in sizes]
                choices.insert(0, ('', format_lazy(_("Inherit margin from {}"), previous_label)))
            previous_label = bp.label
            form_fields['margins_{}'.format(bp.name)] = ChoiceField(
                label=format_lazy(_("Margins for {breakpoint}"), breakpoint=bp.label),
                choices=choices,
                required=False,
                initial='',
            )
        return form_fields

    @property
    def paddings(cls):
        form_fields = {}
        choices_format = [
            ('p-{}{}', _("4 sided padding ({})")),
            ('px-{}{}', _("Horizontal padding ({})")),
            ('py-{}{}', _("Vertical padding ({})")),
            ('pt-{}{}', _("Top padding ({})")),
            ('pe-{}{}', _("Right padding ({})")),
            ('pb-{}{}', _("Bottom padding ({})")),
            ('ps-{}{}', _("Left padding ({})")),
        ]
        sizes = range(0, 6)
        previous_label = ''
        for bp in Breakpoint:
            if bp == Breakpoint.xs:
                choices = [(c.format('', s), format_lazy(l, s)) for c, l in choices_format for s in sizes]
                choices.insert(0, ('', _("No Padding")))
            else:
                choices = [(c.format(bp.name + '-', s), format_lazy(l, s)) for c, l in choices_format for s in sizes]
                choices.insert(0, ('', format_lazy(_("Inherit padding from {}"), previous_label)))
            previous_label = bp.label
            form_fields['padding_{}'.format(bp.name)] = ChoiceField(
                label=format_lazy(_("Padding for {breakpoint}"), breakpoint=bp.label),
                choices=choices,
                required=False,
                initial='',
            )
        return form_fields

    @property
    def floats(cls):
        form_fields = {}
        choices_format = [
            ('float-{}none', _("Do not float")),
            ('float-{}start', _("Float left")),
            ('float-{}end', _("Float right")),
        ]
        previous_label = ''
        for bp in Breakpoint:
            if bp == Breakpoint.xs:
                choices = [(c.format(''), l) for c, l in choices_format]
                choices.insert(0, ('', _("Unset")))
            else:
                choices = [(c.format(bp.name + '-'), l) for c, l in choices_format]
                choices.insert(0, ('', format_lazy(_("Inherit float from {}"), previous_label)))
            previous_label = bp.label
            form_fields['float_{}'.format(bp.name)] = ChoiceField(
                label=format_lazy(_("Floats for {breakpoint}"), breakpoint=bp.label),
                choices=choices,
                required=False,
                initial='',
            )
        return form_fields


class AspectRatioChoicesFormMixin:
    """
    A mixin class to be added to a model form if used together with the ``AspectRatioChoicesMixin``.
    """
    observed_changes = set([
        'image',
        'aspect_ratio',
        *(f'aspect_ratio_{bp.name}' for bp in Breakpoint if bp != Breakpoint.xs),
    ])

    def order_fields(self, field_order):
        """
        `aspect_ratio_…` fields for breakpoints other than "xs" are inserted at runtime by `get_model_form`.
        Reorder these fields so that they appear right after the `aspect_ratio` field.
        """
        if field_order is None:
            field_order = self.base_fields.keys()
        ordered_fields, ar_index = [], 0
        for index, field_name in enumerate(field_order):
            if field_name == 'aspect_ratio':
                ar_index = index + 1
            if field_name.startswith('aspect_ratio_'):
                ordered_fields.insert(ar_index, field_name)
            else:
                ordered_fields.append(field_name)
        super().order_fields(ordered_fields)

    def full_clean(self):
        super().full_clean()
        if hasattr(self, 'cleaned_data') and self.observed_changes.intersection(self.changed_data):
            self.instance.glossary.pop('cached_sources', None)


class AspectRatioChoicesMixin:
    """
    A mixin class to be added to a plugin inheriting from ``BootstrapPluginBase``. It extends the plugin's editor
    form with aspect ratio choices for each breakpoint defined in the plugin's glossary.
    """

    def get_model_form(self, **kwargs):
        if self.object and self.object.pk:
            breakpoints = self.get_breakpoints(self.object)
        elif 'plugin_parent' in self.request.GET:
            breakpoints = self.get_breakpoints(CMSPlugin.objects.get(pk=self.request.GET['plugin_parent']))
        else:
            breakpoints = []
        if 'xs' in breakpoints:
            breakpoints.remove('xs')

        model_form = super().get_model_form(**kwargs)
        glossary_fields = list(model_form.Meta.fields_map['glossary'])
        attrs, prev_bp = {}, 'xs'
        for index, bp in enumerate(breakpoints, glossary_fields.index('aspect_ratio') + 1):
            if bp == 'xs':
                continue
            field_name = f'aspect_ratio_{bp}'
            attrs[field_name] = AspectRatioChoiceField(
                Breakpoint[bp],
                required=False,
                add_original=model_form.base_fields['aspect_ratio'].add_original,
                empty_label=_("Inherit from “Aspect Ratio for ‘{}’”").format(Breakpoint[prev_bp].label),
                widget=model_form.base_fields['aspect_ratio'].widget,
            )
            glossary_fields.insert(index, field_name)

        attrs['Meta'] = type('Meta', (model_form.Meta,), {
            'fields_map': {'glossary': glossary_fields},
        })
        model_form = type(model_form.__name__, (AspectRatioChoicesFormMixin, *model_form.__mro__), attrs)
        return model_form


VerticalMarginsMixin = BootstrapUtilities(BootstrapUtilities.vertical_margins)
PaddingsMixin = BootstrapUtilities(BootstrapUtilities.paddings)


class HidePluginMixin:
    """
    Add this mixin class to make other plugins hidable.

    Their editor then offer an additional checkbox, which if checked hides that plugin during the rendering phase.
    """
    suppress_template = engines['django'].from_string('')
    hiding_template_string = '''
{{% load cms_tags %}}
<div style="display: none;">
{{% for plugin in instance.child_plugin_instances %}}{{% render_plugin plugin %}}{{% endfor %}}
</div>
<style>
div.cms .cms-structure .cms-draggable-{plugin_id} .cms-dragitem {{
color: gray;
background-color: lightgray;
background-image: repeating-linear-gradient(-45deg, transparent, transparent 4px, rgba(255,255,255,.5) 4px, rgba(255,255,255,.5) 8px);
background-size: contain;
}}
</style>
'''

    def get_model_form(self, **kwargs):
        model_form = super().get_model_form(**kwargs)
        attrs = {
            'hide_plugin': BooleanField(
                label=_("Hide element"),
                required=False,
                help_text=_("Hide this element and all of its descendants from the web-page."),
            ),
            'Meta': type('Meta', (model_form.Meta,), {
                'fields_map': {'glossary': [*model_form.Meta.fields_map['glossary'], 'hide_plugin']},
            }),
        }
        return type(model_form.__name__, model_form.__mro__, attrs)

    def in_edit_mode(self, request, placeholder):
        """
        Returns True, if the plugin is in "edit mode".
        """
        toolbar = getattr(request, 'toolbar', None)
        edit_mode = getattr(toolbar, 'edit_mode_active', False) and getattr(placeholder, 'is_editable', True)
        if edit_mode:
            edit_mode = placeholder.has_change_permission(request.user)
        return edit_mode

    def get_render_template(self, context, instance, placeholder):
        if instance.glossary.get('hide_plugin'):
            if self.in_edit_mode(context['request'], placeholder):
                # in edit mode we actually must render the children, otherwise they won't show
                # up in Structure Mode
                template_string = self.hiding_template_string.format(plugin_id=instance.pk)
                return engines['django'].from_string(template_string)
            else:
                return self.suppress_template

        super_self = super(HidePluginMixin, self)
        if hasattr(super_self, 'get_render_template'):
            template = super_self.get_render_template(context, instance, placeholder)
        elif getattr(self, 'render_template', False):
            template = getattr(self, 'render_template', False)
        else:
            template = None
        if not template:
            raise ImproperlyConfigured("Plugin {} has no render_template.".format(self.__class__))
        return template
