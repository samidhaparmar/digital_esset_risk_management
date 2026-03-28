import 'dart:math' as math;

import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

class ChartPoint {
  const ChartPoint({
    required this.label,
    required this.value,
  });

  final String label;
  final double value;
}

class TerminalLineChart extends StatelessWidget {
  const TerminalLineChart({
    required this.points,
    required this.color,
    required this.valueFormatter,
    this.height = 240,
    this.minY,
    this.maxY,
    super.key,
  });

  final List<ChartPoint> points;
  final Color color;
  final String Function(double value) valueFormatter;
  final double height;
  final double? minY;
  final double? maxY;

  @override
  Widget build(BuildContext context) {
    if (points.isEmpty) {
      return _ChartEmptyState(height: height, message: 'No chart data available yet.');
    }

    final values = points.map((point) => point.value).toList();
    final computedMin = minY ?? values.reduce(math.min);
    final computedMax = maxY ?? values.reduce(math.max);
    final range = computedMax - computedMin;
    final chartMin = range == 0 ? computedMin - 1 : computedMin - range * 0.12;
    final chartMax = range == 0 ? computedMax + 1 : computedMax + range * 0.12;
    final interval = points.length <= 3 ? 1 : math.max(1, (points.length / 4).floor());

    return SizedBox(
      height: height,
      child: LineChart(
        LineChartData(
          minY: chartMin,
          maxY: chartMax,
          gridData: FlGridData(
            show: true,
            drawVerticalLine: false,
            horizontalInterval: (chartMax - chartMin) / 4,
            getDrawingHorizontalLine: (_) => const FlLine(
              color: Color(0xFF22304F),
              strokeWidth: 0.8,
            ),
          ),
          borderData: FlBorderData(
            show: true,
            border: const Border(
              left: BorderSide(color: Color(0xFF22304F)),
              bottom: BorderSide(color: Color(0xFF22304F)),
            ),
          ),
          titlesData: FlTitlesData(
            topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
            rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
            leftTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                reservedSize: 60,
                interval: (chartMax - chartMin) / 4,
                getTitlesWidget: (value, meta) => Text(
                  valueFormatter(value),
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: const Color(0xFF94A6C8),
                    fontSize: 10,
                  ),
                ),
              ),
            ),
            bottomTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                interval: interval.toDouble(),
                reservedSize: 28,
                getTitlesWidget: (value, meta) {
                  final index = value.toInt();
                  if (index < 0 || index >= points.length) {
                    return const SizedBox.shrink();
                  }
                  return Padding(
                    padding: const EdgeInsets.only(top: 8),
                    child: Text(
                      points[index].label,
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: const Color(0xFF94A6C8),
                        fontSize: 10,
                      ),
                    ),
                  );
                },
              ),
            ),
          ),
          lineTouchData: LineTouchData(
            handleBuiltInTouches: true,
            touchTooltipData: LineTouchTooltipData(
              getTooltipColor: (_) => const Color(0xFF0F172B),
              tooltipRoundedRadius: 10,
              getTooltipItems: (spots) => spots
                  .map(
                    (spot) => LineTooltipItem(
                      '${points[spot.x.toInt()].label}\n${valueFormatter(spot.y)}',
                      const TextStyle(
                        color: Color(0xFFE6EDF7),
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  )
                  .toList(),
            ),
          ),
          lineBarsData: [
            LineChartBarData(
              spots: [
                for (var index = 0; index < points.length; index += 1)
                  FlSpot(index.toDouble(), points[index].value),
              ],
              isCurved: true,
              color: color,
              barWidth: 2.5,
              isStrokeCapRound: true,
              dotData: FlDotData(
                show: points.length <= 10,
                getDotPainter: (_, __, ___, ____) => FlDotCirclePainter(
                  radius: 2.2,
                  color: color,
                  strokeColor: const Color(0xFF0B1020),
                  strokeWidth: 1,
                ),
              ),
              belowBarData: BarAreaData(
                show: true,
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    color.withOpacity(0.28),
                    color.withOpacity(0.02),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _ChartEmptyState extends StatelessWidget {
  const _ChartEmptyState({
    required this.height,
    required this.message,
  });

  final double height;
  final String message;

  @override
  Widget build(BuildContext context) {
    return Container(
      height: height,
      alignment: Alignment.center,
      decoration: BoxDecoration(
        color: const Color(0xFF0F172B),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: const Color(0xFF22304F)),
      ),
      child: Text(
        message,
        style: Theme.of(context).textTheme.bodySmall?.copyWith(
          color: const Color(0xFF94A6C8),
        ),
      ),
    );
  }
}
