import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/states.dart';

const _collapsed = 8;

/// «Уже есть»: поиск по существующим признакам, свёрнуто до восьми.
class FeatureCatalog extends ConsumerStatefulWidget {
  const FeatureCatalog({super.key});

  @override
  ConsumerState<FeatureCatalog> createState() => _FeatureCatalogState();
}

class _FeatureCatalogState extends ConsumerState<FeatureCatalog> {
  var _query = '';
  var _all = false;

  @override
  Widget build(BuildContext context) => ref
      .watch(catalogProvider)
      .when(
        loading: () => const Skeleton(lines: 3, label: 'Загружаем условия'),
        error: (e, _) => ErrorView(error: e, onRetry: () => ref.invalidate(catalogProvider)),
        data: (list) => list.isEmpty
            ? const EmptyView(
                icon: Icons.category_outlined,
                title: 'Условий пока нет',
                text: 'Условия появятся после загрузки данных',
              )
            : _panel(context, list),
      );

  Widget _panel(BuildContext context, List<FeatureInfo> list) {
    final q = _query.trim().toLowerCase();
    final found = list.where((f) => f.spec.titleRu.toLowerCase().contains(q)).toList();
    final shown = _all || q.isNotEmpty ? found : found.take(_collapsed).toList();
    return Panel(
      title: 'Уже есть',
      icon: Icons.category_rounded,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          TextField(
            onChanged: (v) => setState(() => _query = v),
            decoration: const InputDecoration(
              hintText: 'Найти условие',
              prefixIcon: Icon(Icons.search_rounded),
            ),
          ),
          const SizedBox(height: 8),
          if (found.isEmpty)
            const EmptyView(title: 'Ничего не нашли', text: 'Попробуйте другое слово')
          else
            for (var i = 0; i < shown.length; i++) ...[
              if (i > 0) const Divider(),
              _CatalogRow(info: shown[i]),
            ],
          if (!_all && q.isEmpty && found.length > _collapsed)
            Align(
              alignment: Alignment.centerLeft,
              child: TextButton(
                onPressed: () => setState(() => _all = true),
                child: Text('Показать все (${found.length})'),
              ),
            ),
        ],
      ),
    );
  }
}

class _CatalogRow extends StatelessWidget {
  const _CatalogRow({required this.info});

  final FeatureInfo info;

  @override
  Widget build(BuildContext context) {
    final c = info.coverage;
    final group = info.spec.group.name;
    return Semantics(
      container: true,
      label: '${info.spec.titleRu}: известно ${c.known} из ${c.unitsTotal}',
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 10),
        child: Row(
          children: [
            Icon(featureIcon(info.spec.code, group: snake(group)), size: 22, color: Palette.ink2),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(info.spec.titleRu, style: Theme.of(context).textTheme.titleSmall),
                  Text(groupLabel(group), style: Theme.of(context).textTheme.bodySmall),
                ],
              ),
            ),
            _Coverage(c),
          ],
        ),
      ),
    );
  }
}

/// Покрытие признака: полоска и доля отелей, у которых ответ уже известен (полоска без числа непонятна).
class _Coverage extends StatelessWidget {
  const _Coverage(this.c);

  final FeatureInfoCoverage c;

  @override
  Widget build(BuildContext context) {
    final share = c.unitsTotal == 0 ? 0.0 : c.known / c.unitsTotal;
    return Tooltip(
      message: 'Известно ${c.known} из ${c.unitsTotal}',
      child: Row(
        children: [
          SizedBox(
            width: 72,
            child: ClipRRect(
              borderRadius: Radii.s,
              child: LinearProgressIndicator(value: share, minHeight: 6),
            ),
          ),
          SizedBox(
            width: 44,
            child: Text(
              '${(share * 100).round()}%',
              textAlign: TextAlign.end,
              style: numeric(size: 12, color: Palette.ink2),
            ),
          ),
        ],
      ),
    );
  }
}
