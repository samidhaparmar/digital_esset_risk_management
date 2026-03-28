import 'package:flutter/material.dart';

Color severityColor(String severity) {
  switch (severity.toLowerCase()) {
    case 'critical':
      return const Color(0xFFFF6B6B);
    case 'high':
      return const Color(0xFFFFB454);
    case 'medium':
      return const Color(0xFF57A6FF);
    case 'low':
      return const Color(0xFF3DD9B4);
    default:
      return const Color(0xFF94A6C8);
  }
}

Color statusColor(String status) {
  switch (status.toLowerCase()) {
    case 'new':
      return const Color(0xFFFFB454);
    case 'under_review':
      return const Color(0xFF57A6FF);
    case 'closed':
      return const Color(0xFF3DD9B4);
    case 'active':
      return const Color(0xFF3DD9B4);
    case 'inactive':
      return const Color(0xFF94A6C8);
    default:
      return const Color(0xFF94A6C8);
  }
}

Color riskColor(String risk) {
  switch (risk.toLowerCase()) {
    case 'high':
      return const Color(0xFFFF6B6B);
    case 'medium':
      return const Color(0xFFFFB454);
    case 'low':
      return const Color(0xFF3DD9B4);
    default:
      return const Color(0xFF94A6C8);
  }
}

String formatCompactNumber(num? value, {int decimals = 1}) {
  if (value == null) {
    return '--';
  }

  final absolute = value.abs();
  if (absolute >= 1000000000) {
    return '${(value / 1000000000).toStringAsFixed(decimals)}B';
  }
  if (absolute >= 1000000) {
    return '${(value / 1000000).toStringAsFixed(decimals)}M';
  }
  if (absolute >= 1000) {
    return '${(value / 1000).toStringAsFixed(decimals)}K';
  }
  if (absolute >= 100) {
    return value.toStringAsFixed(0);
  }
  if (absolute >= 10) {
    return value.toStringAsFixed(1);
  }
  return value.toStringAsFixed(2);
}

String formatCurrencyCompact(num? value) {
  if (value == null) {
    return '--';
  }
  return '\$${formatCompactNumber(value)}';
}

String formatChartTime(DateTime value) {
  final hour = value.hour.toString().padLeft(2, '0');
  final minute = value.minute.toString().padLeft(2, '0');
  return '$hour:$minute';
}

String formatShortDateTime(DateTime value) {
  final month = value.month.toString().padLeft(2, '0');
  final day = value.day.toString().padLeft(2, '0');
  final hour = value.hour.toString().padLeft(2, '0');
  final minute = value.minute.toString().padLeft(2, '0');
  return '$month/$day $hour:$minute';
}

String formatAddress(String address) {
  if (address.length <= 14) {
    return address;
  }
  return '${address.substring(0, 8)}...${address.substring(address.length - 6)}';
}
