import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json
import os

class AnalyticsSystem:
    """Advanced analytics system for face verification data"""
    
    def __init__(self, history_file: str = "verification_history.csv"):
        self.history_file = history_file
        self.df = self.load_data()
    
    def load_data(self) -> pd.DataFrame:
        """Load verification history data"""
        if os.path.exists(self.history_file):
            try:
                df = pd.read_csv(self.history_file)
                # Convert date column to datetime
                if 'Date' in df.columns:
                    df['Date'] = pd.to_datetime(df['Date'])
                # Convert similarity to numeric
                if 'Similarity' in df.columns:
                    df['Similarity_Numeric'] = pd.to_numeric(df['Similarity'], errors='coerce')
                return df
            except Exception as e:
                print(f"Error loading data: {e}")
                return pd.DataFrame()
        return pd.DataFrame()
    
    def refresh_data(self) -> None:
        """Refresh data from file"""
        self.df = self.load_data()
    
    def get_basic_stats(self) -> Dict:
        """Get basic statistics"""
        if self.df.empty:
            return {}
        
        stats = {
            'total_verifications': len(self.df),
            'successful_matches': len(self.df[self.df['Match'] == 'YES']),
            'failed_matches': len(self.df[self.df['Match'] == 'NO']),
            'success_rate': 0.0,
            'avg_similarity': 0.0,
            'median_similarity': 0.0,
            'min_similarity': 0.0,
            'max_similarity': 0.0
        }
        
        if stats['total_verifications'] > 0:
            stats['success_rate'] = (stats['successful_matches'] / stats['total_verifications']) * 100
        
        if 'Similarity_Numeric' in self.df.columns:
            similarity_data = self.df['Similarity_Numeric'].dropna()
            if len(similarity_data) > 0:
                stats['avg_similarity'] = similarity_data.mean()
                stats['median_similarity'] = similarity_data.median()
                stats['min_similarity'] = similarity_data.min()
                stats['max_similarity'] = similarity_data.max()
        
        return stats
    
    def get_time_analysis(self) -> Dict:
        """Get time-based analysis"""
        if self.df.empty or 'Date' not in self.df.columns:
            return {}
        
        df = self.df.copy()
        df['Hour'] = df['Date'].dt.hour
        df['Day'] = df['Date'].dt.day_name()
        df['Month'] = df['Date'].dt.month
        df['Year'] = df['Date'].dt.year
        df['Weekday'] = df['Date'].dt.weekday
        
        # Hourly distribution
        hourly_dist = df['Hour'].value_counts().sort_index()
        
        # Daily distribution
        daily_dist = df['Day'].value_counts()
        
        # Monthly distribution
        monthly_dist = df.groupby(['Year', 'Month']).size().reset_index(name='Count')
        
        # Weekly trend
        weekly_trend = df.groupby(df['Date'].dt.isocalendar().week).size()
        
        return {
            'hourly_distribution': hourly_dist,
            'daily_distribution': daily_dist,
            'monthly_distribution': monthly_dist,
            'weekly_trend': weekly_trend
        }
    
    def get_performance_metrics(self) -> Dict:
        """Get performance metrics"""
        if self.df.empty:
            return {}
        
        df = self.df.copy()
        
        # Success rate over time
        if 'Date' in df.columns:
            daily_success = df.groupby(df['Date'].dt.date).agg({
                'Match': lambda x: (x == 'YES').sum() / len(x) * 100
            }).reset_index()
            daily_success.columns = ['Date', 'Success_Rate']
        else:
            daily_success = pd.DataFrame()
        
        # Similarity score analysis
        if 'Similarity_Numeric' in df.columns:
            similarity_stats = df['Similarity_Numeric'].describe()
            similarity_bins = pd.cut(df['Similarity_Numeric'], bins=10, labels=False)
            similarity_dist = similarity_bins.value_counts().sort_index()
        else:
            similarity_stats = pd.Series()
            similarity_dist = pd.Series()
        
        # Error analysis
        if 'Match' in df.columns:
            error_analysis = df['Match'].value_counts()
        else:
            error_analysis = pd.Series()
        
        return {
            'daily_success_rate': daily_success,
            'similarity_statistics': similarity_stats,
            'similarity_distribution': similarity_dist,
            'error_analysis': error_analysis
        }
    
    def get_user_analytics(self) -> Dict:
        """Get user-specific analytics"""
        if self.df.empty:
            return {}
        
        df = self.df.copy()
        
        # User verification count
        user_counts = df['Name'].value_counts()
        
        # User success rates
        user_success = df.groupby('Name').agg({
            'Match': lambda x: (x == 'YES').sum() / len(x) * 100
        }).reset_index()
        user_success.columns = ['Name', 'Success_Rate']
        
        # Top performing users
        top_users = user_success.nlargest(10, 'Success_Rate')
        
        # User activity over time
        if 'Date' in df.columns:
            user_activity = df.groupby(['Name', df['Date'].dt.date]).size().reset_index(name='Count')
            user_activity.columns = ['Name', 'Date', 'Verifications']
        else:
            user_activity = pd.DataFrame()
        
        return {
            'user_verification_counts': user_counts,
            'user_success_rates': user_success,
            'top_performing_users': top_users,
            'user_activity': user_activity
        }
    
    def create_dashboard_charts(self) -> Dict:
        """Create comprehensive dashboard charts"""
        charts = {}
        
        # Basic stats summary
        stats = self.get_basic_stats()
        if stats:
            # Success rate gauge
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=stats['success_rate'],
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Success Rate (%)"},
                delta={'reference': 80},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 50], 'color': "lightgray"},
                        {'range': [50, 80], 'color': "yellow"},
                        {'range': [80, 100], 'color': "green"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ))
            charts['success_gauge'] = fig_gauge
        
        # Time analysis charts
        time_analysis = self.get_time_analysis()
        if time_analysis:
            # Hourly distribution
            if not time_analysis['hourly_distribution'].empty:
                fig_hourly = px.bar(
                    x=time_analysis['hourly_distribution'].index,
                    y=time_analysis['hourly_distribution'].values,
                    title="Verifications by Hour of Day",
                    labels={'x': 'Hour', 'y': 'Count'}
                )
                charts['hourly_chart'] = fig_hourly
            
            # Daily distribution
            if not time_analysis['daily_distribution'].empty:
                fig_daily = px.bar(
                    x=time_analysis['daily_distribution'].index,
                    y=time_analysis['daily_distribution'].values,
                    title="Verifications by Day of Week",
                    labels={'x': 'Day', 'y': 'Count'}
                )
                charts['daily_chart'] = fig_daily
        
        # Performance charts
        performance = self.get_performance_metrics()
        if performance:
            # Daily success rate trend
            if not performance['daily_success_rate'].empty:
                fig_trend = px.line(
                    performance['daily_success_rate'],
                    x='Date',
                    y='Success_Rate',
                    title="Daily Success Rate Trend",
                    labels={'Success_Rate': 'Success Rate (%)'}
                )
                charts['trend_chart'] = fig_trend
            
            # Similarity distribution
            if not performance['similarity_distribution'].empty:
                fig_similarity = px.histogram(
                    x=self.df['Similarity_Numeric'].dropna(),
                    nbins=20,
                    title="Similarity Score Distribution",
                    labels={'x': 'Similarity Score', 'count': 'Frequency'}
                )
                charts['similarity_chart'] = fig_similarity
        
        # User analytics charts
        user_analytics = self.get_user_analytics()
        if user_analytics:
            # Top users by verification count
            if not user_analytics['user_verification_counts'].empty:
                top_users_count = user_analytics['user_verification_counts'].head(10)
                fig_users = px.bar(
                    x=top_users_count.values,
                    y=top_users_count.index,
                    orientation='h',
                    title="Top Users by Verification Count",
                    labels={'x': 'Verification Count', 'y': 'User'}
                )
                charts['users_chart'] = fig_users
        
        return charts
    
    def generate_report(self, report_type: str = "comprehensive") -> Dict:
        """Generate comprehensive analytics report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'report_type': report_type,
            'summary': {},
            'charts': {},
            'recommendations': []
        }
        
        # Basic statistics
        stats = self.get_basic_stats()
        report['summary']['basic_stats'] = stats
        
        # Time analysis
        time_analysis = self.get_time_analysis()
        report['summary']['time_analysis'] = time_analysis
        
        # Performance metrics
        performance = self.get_performance_metrics()
        report['summary']['performance'] = performance
        
        # User analytics
        user_analytics = self.get_user_analytics()
        report['summary']['user_analytics'] = user_analytics
        
        # Generate recommendations
        recommendations = self._generate_recommendations(stats, performance)
        report['recommendations'] = recommendations
        
        # Create charts
        charts = self.create_dashboard_charts()
        report['charts'] = charts
        
        return report
    
    def _generate_recommendations(self, stats: Dict, performance: Dict) -> List[str]:
        """Generate actionable recommendations based on data"""
        recommendations = []
        
        if stats['success_rate'] < 70:
            recommendations.append("Success rate is below 70%. Consider adjusting the similarity threshold or improving image quality requirements.")
        
        if stats['success_rate'] > 95:
            recommendations.append("Success rate is very high (>95%). Consider tightening security by increasing the similarity threshold.")
        
        if 'Similarity_Numeric' in self.df.columns:
            avg_sim = stats['avg_similarity']
            if avg_sim < 0.5:
                recommendations.append("Average similarity score is low. Review image preprocessing and face extraction quality.")
            elif avg_sim > 0.8:
                recommendations.append("Average similarity score is very high. Consider if the threshold is too lenient.")
        
        if stats['total_verifications'] < 10:
            recommendations.append("Limited data available. Continue collecting verification data for better insights.")
        
        # Time-based recommendations
        if 'time_analysis' in performance:
            time_analysis = self.get_time_analysis()
            if not time_analysis['hourly_distribution'].empty:
                peak_hour = time_analysis['hourly_distribution'].idxmax()
                recommendations.append(f"Peak verification activity occurs at {peak_hour}:00. Consider resource allocation accordingly.")
        
        return recommendations
    
    def export_report(self, report: Dict, format: str = "json") -> str:
        """Export report in specified format"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format.lower() == "json":
            filename = f"analytics_report_{timestamp}.json"
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            return filename
        
        elif format.lower() == "csv":
            # Export summary data to CSV
            filename = f"analytics_summary_{timestamp}.csv"
            
            # Create summary DataFrame
            summary_data = []
            for category, data in report['summary'].items():
                if isinstance(data, dict):
                    for key, value in data.items():
                        summary_data.append({
                            'Category': category,
                            'Metric': key,
                            'Value': str(value)
                        })
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_csv(filename, index=False)
            return filename
        
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def get_real_time_metrics(self) -> Dict:
        """Get real-time metrics for live dashboard"""
        if self.df.empty:
            return {}
        
        # Today's verifications
        today = datetime.now().date()
        today_data = self.df[self.df['Date'].dt.date == today]
        
        # This week's verifications
        week_start = today - timedelta(days=today.weekday())
        week_data = self.df[self.df['Date'].dt.date >= week_start]
        
        # This month's verifications
        month_start = today.replace(day=1)
        month_data = self.df[self.df['Date'].dt.date >= month_start]
        
        real_time_metrics = {
            'today': {
                'total': len(today_data),
                'successful': len(today_data[today_data['Match'] == 'YES']),
                'success_rate': len(today_data[today_data['Match'] == 'YES']) / len(today_data) * 100 if len(today_data) > 0 else 0
            },
            'this_week': {
                'total': len(week_data),
                'successful': len(week_data[week_data['Match'] == 'YES']),
                'success_rate': len(week_data[week_data['Match'] == 'YES']) / len(week_data) * 100 if len(week_data) > 0 else 0
            },
            'this_month': {
                'total': len(month_data),
                'successful': len(month_data[month_data['Match'] == 'YES']),
                'success_rate': len(month_data[month_data['Match'] == 'YES']) / len(month_data) * 100 if len(month_data) > 0 else 0
            }
        }
        
        return real_time_metrics

# Example usage
if __name__ == "__main__":
    analytics = AnalyticsSystem()
    
    # Generate comprehensive report
    report = analytics.generate_report("comprehensive")
    
    # Print summary
    print("=== Analytics Report ===")
    print(f"Total verifications: {report['summary']['basic_stats']['total_verifications']}")
    print(f"Success rate: {report['summary']['basic_stats']['success_rate']:.1f}%")
    print(f"Average similarity: {report['summary']['basic_stats']['avg_similarity']:.3f}")
    
    # Print recommendations
    print("\n=== Recommendations ===")
    for rec in report['recommendations']:
        print(f"- {rec}")
    
    # Export report
    json_file = analytics.export_report(report, "json")
    print(f"\nReport exported to: {json_file}")
    
    # Get real-time metrics
    real_time = analytics.get_real_time_metrics()
    print(f"\nToday's verifications: {real_time['today']['total']}")
    print(f"Today's success rate: {real_time['today']['success_rate']:.1f}%")
