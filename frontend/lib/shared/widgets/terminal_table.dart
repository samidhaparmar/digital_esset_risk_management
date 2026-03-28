import 'package:flutter/material.dart';

class TerminalTable extends StatelessWidget {
  const TerminalTable({
    required this.columns,
    required this.rows,
    this.emptyMessage = 'No rows available.',
    super.key,
  });

  final List<String> columns;
  final List<List<Widget>> rows;
  final String emptyMessage;

  @override
  Widget build(BuildContext context) {
    if (rows.isEmpty) {
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 28),
        child: Text(
          emptyMessage,
          style: Theme.of(context).textTheme.bodySmall?.copyWith(
            color: const Color(0xFF94A6C8),
          ),
        ),
      );
    }

    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Theme(
        data: Theme.of(context).copyWith(
          dividerColor: const Color(0xFF22304F),
        ),
        child: DataTable(
          columnSpacing: 24,
          horizontalMargin: 10,
          headingRowHeight: 42,
          dataRowMinHeight: 48,
          dataRowMaxHeight: 68,
          columns: columns
              .map(
                (column) => DataColumn(
                  label: Text(
                    column,
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(
                      color: const Color(0xFF94A6C8),
                      fontWeight: FontWeight.w700,
                      letterSpacing: 0.2,
                    ),
                  ),
                ),
              )
              .toList(),
          rows: rows
              .map(
                (cells) => DataRow(
                  cells: cells.map(DataCell.new).toList(),
                ),
              )
              .toList(),
        ),
      ),
    );
  }
}
