import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

class DistributionSlice {
  const DistributionSlice({
    required this.label,
    required this.value,
    required this.color,
  });

  final String label;
  final double value;
  final Color color;
}

class TerminalDistributionChart extends StatelessWidget {
  const TerminalDistributionChart({
    required this.slices,
    this.height = 220,
    super.key,
  });

  final List<DistributionSlice> slices;
  final double height;

  @override
  Widget build(BuildContext context) {
    if (slices.isEmpty || slices.every((slice) => slice.value <= 0)) {
      return Container(
        height: height,
        alignment: Alignment.center,
        decoration: BoxDecoration(
          color: const Color(0xFF0F172B),
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: const Color(0xFF22304F)),
        ),
        child: Text(
          'No distribution data available yet.',
          style: Theme.of(context).textTheme.bodySmall?.copyWith(
            color: const Color(0xFF94A6C8),
          ),
        ),
      );
    }

    final total = slices.fold<double>(0, (sum, slice) => sum + slice.value);

    return SizedBox(
      height: height,
      child: Row(
        children: [
          Expanded(
            child: PieChart(
              PieChartData(
                centerSpaceRadius: 42,
                sectionsSpace: 2,
                startDegreeOffset: -90,
                sections: slices
                    .map(
                      (slice) => PieChartSectionData(
                        value: slice.value,
                        color: slice.color,
                        radius: 42,
                        title: '${((slice.value / total) * 100).round()}%',
                        titleStyle: const TextStyle(
                          color: Color(0xFFE6EDF7),
                          fontSize: 11,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                    )
                    .toList(),
              ),
            ),
          ),
          const SizedBox(width: 16),
          SizedBox(
            width: 150,
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: slices
                  .map(
                    (slice) => Padding(
                      padding: const EdgeInsets.only(bottom: 12),
                      child: Row(
                        children: [
                          Container(
                            width: 10,
                            height: 10,
                            decoration: BoxDecoration(
                              color: slice.color,
                              borderRadius: BorderRadius.circular(999),
                            ),
                          ),
                          const SizedBox(width: 8),
                          Expanded(
                            child: Text(
                              slice.label,
                              style: Theme.of(context).textTheme.bodySmall,
                            ),
                          ),
                          Text(
                            slice.value.toStringAsFixed(0),
                            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: const Color(0xFF94A6C8),
                            ),
                          ),
                        ],
                      ),
                    ),
                  )
                  .toList(),
            ),
          ),
        ],
      ),
    );
  }
}
